# Integrantes do grupo (ordem alfabética):
# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

import sys
import io
import os

# Importa os módulos do projeto
from leitor    import lerArquivo, tokens_para_strings, _tokenizar_linha, LexerError
from gramatica import construirGramatica
from analisador import parsear
from arvore    import gerarArvore
from semantico import (TabelaSimbolos, verificarTipos,
                       ErroSemantico, _eh_int_literal, _eh_real_literal)

# =-=-=-=-= Infraestrutura de testes =-=-=-=-=

_PASS = 0
_FAIL = 0
_ERROS_DETALHADOS = []

# Suprime a saída da gramática durante os testes
_stdout_orig = sys.stdout
_stderr_orig = sys.stderr


def _silenciar():
    sys.stdout = io.StringIO()
    sys.stderr = io.StringIO()


def _restaurar():
    sys.stdout = _stdout_orig
    sys.stderr = _stderr_orig


def _ok(nome: str):
    global _PASS
    _PASS += 1
    print(f"   PASS | {nome}")


def _falhou(nome: str, detalhe: str = ""):
    global _FAIL
    _FAIL += 1
    msg = f"   FAIL | {nome}"
    if detalhe:
        msg += f"\n           {detalhe}"
    print(msg)
    _ERROS_DETALHADOS.append(msg)


def _secao(titulo: str):
    print(f"\n{'=-'*27}")
    print(f"  {titulo}")
    print(f"{'=-'*27}")


# =-=-=-=-= Helpers =-=-=-=-=

_gramatica = None


def _get_gramatica():
    # Obtém a gramática (construída uma só vez, silenciosamente)
    global _gramatica
    if _gramatica is None:
        _silenciar()
        _gramatica = construirGramatica()
        _restaurar()
    return _gramatica


def _parsear_linha(tokens_str: list) -> object:
    # Parseia uma lista de strings e retorna a derivação
    g = _get_gramatica()
    return parsear(tokens_str, g)


def _sem_erros(tokens_str: list, tabela: TabelaSimbolos = None, nl: int = 1) -> tuple:
    # Parseia e verifica tipos. Retorna (tipo, erros).
    if tabela is None:
        tabela = TabelaSimbolos()
    deriv = _parsear_linha(tokens_str)
    if not deriv.sucesso:
        return "erro_sintatico", [ErroSemantico(nl, deriv.mensagem_erro)]
    arvore = gerarArvore(deriv)
    return verificarTipos(arvore, tabela, nl)


def _arquivo_temp(conteudo: str, nome: str = "_tmp_teste.txt") -> str:
    # Cria arquivo temporário para testes de leitura.
    with open(nome, "w", encoding="utf-8") as f:
        f.write(conteudo)
    return nome


def _limpar_tmp(nome: str = "_tmp_teste.txt"):
    if os.path.exists(nome):
        os.remove(nome)


# =-=-=-=-= 1. ERROS LÉXICOS =-=-=-=-=

def testar_erros_lexicos():
    _secao("1. Erros Léxicos")

    # Token com letra minúscula (identificador inválido)
    try:
        _tokenizar_linha("( 10 abc + )", 1)
        _falhou("Letra minúscula deve gerar LexerError",
                "Esperava exceção, mas nenhuma foi lançada")
    except LexerError:
        _ok("Letra minúscula gera LexerError")

    # Caractere especial inválido
    try:
        _tokenizar_linha("( 10 @# + )", 1)
        _falhou("Caractere '@' deve gerar LexerError")
    except LexerError:
        _ok("Caractere '@' gera LexerError")

    # Número malformado: ponto sem decimais
    try:
        _tokenizar_linha("( 3. 2 + )", 1)
        _falhou("Número '3.' (ponto sem decimais) deve gerar LexerError")
    except LexerError:
        _ok("Número '3.' gera LexerError")

    # Número com dois pontos
    try:
        _tokenizar_linha("( 3.1.4 + )", 1)
        _falhou("Número '3.1.4' deve gerar LexerError")
    except LexerError:
        _ok("Número '3.1.4' gera LexerError")

    # Operador '=' solitário (deve ser '==')
    try:
        _tokenizar_linha("( 5 = 3 )", 1)
        _falhou("Operador '=' isolado deve gerar LexerError")
    except LexerError:
        _ok("Operador '=' isolado gera LexerError")

    # Operador '!' solitário (deve ser '!=')
    try:
        _tokenizar_linha("( 5 ! 3 )", 1)
        _falhou("Operador '!' isolado deve gerar LexerError")
    except LexerError:
        _ok("Operador '!' isolado gera LexerError")

    # Palavra mista maiúsculas/minúsculas
    try:
        _tokenizar_linha("( 10 Abc + )", 1)
        _falhou("Identificador 'Abc' (misto) deve gerar LexerError")
    except LexerError:
        _ok("Identificador 'Abc' (misto) gera LexerError")

    # Tokens válidos NÃO geram erro
    try:
        toks = _tokenizar_linha("( 10 5 + )", 1)
        if len(toks) == 5:
            _ok("Linha válida tokenizada corretamente (5 tokens)")
        else:
            _falhou("Linha válida: número de tokens incorreto", f"Esperava 5, obteve {len(toks)}")
    except LexerError as e:
        _falhou("Linha válida não deve gerar erro", str(e))

    # Comentários *{ }* removidos antes da tokenização
    arquivo = _arquivo_temp("( START )\n( 10 *{ ignorado }* 5 + )\n( END )\n")
    _silenciar()
    linhas, erros = lerArquivo(arquivo)
    _restaurar()
    _limpar_tmp()
    if not erros and len(linhas) == 1:
        _ok("Comentário inline *{ }* removido corretamente")
    else:
        _falhou("Comentário inline deve ser removido", f"erros={erros}, linhas={len(linhas)}")

    # Comentário multilinha
    arquivo = _arquivo_temp(
        "( START )\n*{ comentário\nmultilinha }*\n( 3 4 + )\n( END )\n"
    )
    _silenciar()
    linhas, erros = lerArquivo(arquivo)
    _restaurar()
    _limpar_tmp()
    if not erros and len(linhas) == 1:
        _ok("Comentário multilinha *{ ... }* removido corretamente")
    else:
        _falhou("Comentário multilinha deve ser removido", f"erros={erros}, linhas={len(linhas)}")

    # Arquivo sem START
    arquivo = _arquivo_temp("( 10 5 + )\n( END )\n")
    _silenciar()
    _, erros = lerArquivo(arquivo)
    _restaurar()
    _limpar_tmp()
    if any("START" in e for e in erros):
        _ok("Arquivo sem START reporta erro")
    else:
        _falhou("Arquivo sem START deve reportar erro")

    # Arquivo sem END
    arquivo = _arquivo_temp("( START )\n( 10 5 + )\n")
    _silenciar()
    _, erros = lerArquivo(arquivo)
    _restaurar()
    _limpar_tmp()
    if any("END" in e for e in erros):
        _ok("Arquivo sem END reporta erro")
    else:
        _falhou("Arquivo sem END deve reportar erro")


# =-=-=-=-= 2. ERROS SINTÁTICOS =-=-=-=-=

def testar_erros_sintaticos():
    _secao("2. Erros Sintáticos")

    # Sem parênteses externos
    d = _parsear_linha(["10", "5", "+"])
    if not d.sucesso:
        _ok("Expressão sem parênteses rejeitada")
    else:
        _falhou("Expressão sem parênteses deve ser rejeitada")

    # Parêntese não fechado: tokens extras após análise completa
    d = _parsear_linha(["(", "10", "5", "+"])
    if not d.sucesso:
        _ok("Parêntese não fechado rejeitado")
    else:
        _falhou("Parêntese não fechado deve ser rejeitado")

    # Expressão vazia
    d = _parsear_linha(["(", ")"])
    if not d.sucesso:
        _ok("Expressão vazia '()' rejeitada")
    else:
        _falhou("Expressão vazia '()' deve ser rejeitada")

    # Parêntese fechado antes de abrir
    d = _parsear_linha([")", "10", "5", "+", "("])
    if not d.sucesso:
        _ok("Parêntese fechado antes de abrir rejeitado")
    else:
        _falhou("Parêntese fechado antes de abrir deve ser rejeitado")

    # Expressão válida aceita
    d = _parsear_linha(["(", "10", "5", "+", ")"])
    if d.sucesso:
        _ok("Expressão válida '( 10 5 + )' aceita")
    else:
        _falhou("Expressão válida deve ser aceita", d.mensagem_erro)

    # Expressão aninhada válida
    d = _parsear_linha(["(", "(", "3", "4", "+", ")", "(", "2", "5", "*", ")", "+", ")"])
    if d.sucesso:
        _ok("Expressão aninhada válida aceita")
    else:
        _falhou("Expressão aninhada válida deve ser aceita", d.mensagem_erro)

    # Tokens extras após expressão completa
    d = _parsear_linha(["(", "10", "5", "+", ")", "3"])
    if not d.sucesso:
        _ok("Tokens extras após expressão completa rejeitados")
    else:
        _falhou("Tokens extras após expressão completa devem ser rejeitados")


# =-=-=-=-= 3. ERROS SEMÂNTICOS =-=-=-=-=

def testar_erros_semanticos():
    _secao("3. Erros Semânticos (tipos e variáveis)")

    # Variável não inicializada retorna 0.0 (real), conforme enunciado pág. 758
    tipo, erros = _sem_erros(["(", "X", "5", "+", ")"])
    if not erros and tipo == "real":
        _ok("Variável não inicializada retorna 0.0 (real)")
    else:
        _falhou("Variável não inicializada deve retornar real (0.0)", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Variável não inicializada (MEM) com operação aritmética
    tipo, erros = _sem_erros(["(", "Y", "3.14", "+", ")"])
    if not erros and tipo == "real":
        _ok("MEM não inicializada em operação (0.0 + 3.14 = real)")
    else:
        _falhou("MEM não inicializada deve retornar real", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Variável não inicializada em comparação
    tipo, erros = _sem_erros(["(", "Z", "10.5", "<", ")"])
    if not erros and tipo == "bool":
        _ok("MEM não inicializada em comparação (0.0 < 10.5 = bool)")
    else:
        _falhou("Comparação com MEM não inicializada deve retornar bool", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Variável declarada com MEM e usada (int)
    tabela = TabelaSimbolos()
    _sem_erros(["(", "42", "A", ")"], tabela, nl=1)  # declara A como int
    tipo, erros = _sem_erros(["(", "A", "10", "+", ")"], tabela, nl=2)
    if not erros and tipo == "int":
        _ok("Variável int declarada e usada corretamente")
    else:
        _falhou("Variável declarada deve ser usada sem erro", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Variável declarada como real
    tabela2 = TabelaSimbolos()
    _sem_erros(["(", "3.14", "B", ")"], tabela2, nl=1)  # declara B como real
    tipo2, erros2 = _sem_erros(["(", "B", "1.0", "+", ")"], tabela2, nl=2)
    if not erros2 and tipo2 == "real":
        _ok("Variável real declarada e usada corretamente")
    else:
        _falhou("Variável real declarada deve ser usada sem erro", f"tipo={tipo2}, erros={[str(e) for e in erros2]}")

    # Redefinição de tipo incompatível
    tabela = TabelaSimbolos()
    _sem_erros(["(", "10", "A", ")"], tabela, nl=1)  # A = int
    tipo, erros = _sem_erros(["(", "3.14", "A", ")"], tabela, nl=2)  # A como real → erro
    if erros and "redefin" in erros[0].mensagem.lower():
        _ok("Redefinição de tipo incompatível detectada")
    else:
        _falhou("Redefinição de tipo deve gerar erro", f"erros={[str(e) for e in erros]}")

    # MEM com booleano proibido
    tipo, erros = _sem_erros(["(", "(", "1", "2", ">", ")", "X", ")"])
    if erros and "booleano" in erros[0].mensagem.lower():
        _ok("MEM com booleano rejeitado")
    else:
        _falhou("MEM com booleano deve gerar erro", f"erros={[str(e) for e in erros]}")

    # / exige ambos int
    tipo, erros = _sem_erros(["(", "3.14", "2", "/", ")"])
    if erros and "inteiro" in erros[0].mensagem.lower() or erros and "int" in erros[0].mensagem.lower():
        _ok("Divisão inteira '/' com real detectada")
    else:
        _falhou("'/' com real deve gerar erro", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # % exige ambos int
    tipo, erros = _sem_erros(["(", "5", "2.5", "%", ")"])
    if erros:
        _ok("Módulo '%' com real detectado")
    else:
        _falhou("'%' com real deve gerar erro")

    # ^ exige expoente int
    tipo, erros = _sem_erros(["(", "2", "3.0", "^", ")"])
    if erros and "expoente" in erros[0].mensagem.lower():
        _ok("Potenciação '^' com expoente real detectada")
    else:
        _falhou("'^' com expoente real deve gerar erro", f"erros={[str(e) for e in erros]}")

    # + int int → int
    tipo, erros = _sem_erros(["(", "10", "5", "+", ")"])
    if not erros and tipo == "int":
        _ok("int + int → int")
    else:
        _falhou("int + int deve retornar int", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # + real int → real (promoção)
    tipo, erros = _sem_erros(["(", "3.14", "2", "+", ")"])
    if not erros and tipo == "real":
        _ok("real + int → real (promoção)")
    else:
        _falhou("real + int deve retornar real", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # | → real (divisão real)
    tipo, erros = _sem_erros(["(", "10", "3", "|", ")"])
    if not erros and tipo == "real":
        _ok("int | int → real (divisão real)")
    else:
        _falhou("'|' deve retornar real", f"tipo={tipo}")

    # Operador relacional → bool
    tipo, erros = _sem_erros(["(", "10", "5", ">", ")"])
    if not erros and tipo == "bool":
        _ok("int > int → bool")
    else:
        _falhou("Relacional deve retornar bool", f"tipo={tipo}")

    # RES com N inválido (linha inexistente)
    tabela = TabelaSimbolos()
    tipo, erros = _sem_erros(["(", "5", "RES", ")"], tabela, nl=1)
    if erros and "inexistente" in erros[0].mensagem.lower():
        _ok("RES referência inexistente detectada")
    else:
        _falhou("RES inválido deve gerar erro", f"erros={[str(e) for e in erros]}")

    # RES válido preserva tipo
    tabela = TabelaSimbolos()
    tabela.registrar_resultado("real")  # linha 1 foi real
    tipo, erros = _sem_erros(["(", "1", "RES", ")"], tabela, nl=2)
    if not erros and tipo == "real":
        _ok("RES válido preserva tipo da linha referenciada")
    else:
        _falhou("RES válido deve preservar tipo", f"tipo={tipo}, erros={[str(e) for e in erros]}")


# =-=-=-=-= 4. ESTRUTURAS DE CONTROLE VÁLIDAS =-=-=-=-=

def testar_controle_valido():
    _secao("4. Estruturas de Controle Válidas")

    # IF com condição booleana e ramos do mesmo tipo → válido
    tabela = TabelaSimbolos()
    _sem_erros(["(", "10", "A", ")"], tabela, nl=1)  # A = int
    tipo, erros = _sem_erros(
        ["(", "(", "A", "5", ">", ")", "(", "A", "2", "*", ")", "(", "A", "1", "+", ")", "IF", ")"],
        tabela, nl=2
    )
    if not erros:
        _ok("IF válido (cond:bool, ramos:int) aceito")
    else:
        _falhou("IF válido deve ser aceito", f"erros={[str(e) for e in erros]}")

    # IF com ramos reais → válido
    tipo, erros = _sem_erros(
        ["(", "(", "1", "2", ">", ")", "(", "3.14", "2.0", "*", ")", "(", "1.0", "2.0", "+", ")", "IF", ")"]
    )
    if not erros and tipo == "real":
        _ok("IF com ramos reais aceito → real")
    else:
        _falhou("IF com ramos reais deve ser aceito", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # FOR com condição booleana → válido
    tabela = TabelaSimbolos()
    _sem_erros(["(", "100", "C", ")"], tabela, nl=1)
    tipo, erros = _sem_erros(
        ["(", "(", "C", "0", ">", ")", "(", "C", "1", "+", ")", "FOR", ")"],
        tabela, nl=2
    )
    if not erros:
        _ok("FOR válido (cond:bool) aceito")
    else:
        _falhou("FOR válido deve ser aceito", f"erros={[str(e) for e in erros]}")

    # MEM store e load
    tabela = TabelaSimbolos()
    tipo, erros = _sem_erros(["(", "99", "VAR", ")"], tabela, nl=1)
    if not erros and tipo == "int":
        _ok("MEM store (V MEM) declara variável como int")
    else:
        _falhou("MEM store deve declarar variável", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    tipo, erros = _sem_erros(["(", "VAR", ")"], tabela, nl=2)
    if not erros and tipo == "int":
        _ok("MEM load (MEM) lê variável corretamente")
    else:
        _falhou("MEM load deve retornar tipo da variável", f"tipo={tipo}")


# =-=-=-=-= 5. ERROS SEMÂNTICOS EM ESTRUTURAS DE CONTROLE =-=-=-=-=

def testar_erros_controle():
    _secao("5. Erros Semânticos em Estruturas de Controle")

    # IF com condição não-booleana
    tipo, erros = _sem_erros(
        ["(", "5", "(", "1", "2", "+", ")", "(", "3", "4", "+", ")", "IF", ")"]
    )
    if erros and "bool" in erros[0].mensagem.lower():
        _ok("IF com condição não-booleana (int) detectado")
    else:
        _falhou("IF com condição int deve gerar erro", f"erros={[str(e) for e in erros]}")

    # IF com ramos de tipos diferentes
    tipo, erros = _sem_erros(
        ["(", "(", "1", "2", ">", ")", "(", "3", ")", "(", "3.14", ")", "IF", ")"]
    )
    if erros and ("tipo" in erros[0].mensagem.lower() or "ramo" in erros[0].mensagem.lower()):
        _ok("IF com ramos int vs real detectado")
    else:
        _falhou("IF com ramos de tipos diferentes deve gerar erro",
                f"erros={[str(e) for e in erros]}")

    # FOR com condição não-booleana
    tipo, erros = _sem_erros(
        ["(", "(", "5", ")", "(", "3", "4", "+", ")", "FOR", ")"]
    )
    if erros and "bool" in erros[0].mensagem.lower():
        _ok("FOR com condição não-booleana (int) detectado")
    else:
        _falhou("FOR com condição int deve gerar erro", f"erros={[str(e) for e in erros]}")

    # FOR com variável não declarada na condição → 0 > 0 → bool (válido!)
    tipo, erros = _sem_erros(
        ["(", "(", "NAO_DECLARADA", "0", ">", ")", "(", "1", ")", "FOR", ")"]
    )
    if not erros and tipo == "int":
        _ok("FOR com variável não declarada retorna int (0 > 0 → bool)")
    else:
        _falhou("FOR com variável não declarada deve ser válido", f"tipo={tipo}, erros={[str(e) for e in erros]}")

    tipo, erros = _sem_erros(
        ["(", "(", "COND", ")", "(", "1", ")", "(", "0", ")", "IF", ")"]
    )
    if erros and "bool" in erros[0].mensagem.lower():
        _ok("IF com condição não-bool gera erro (0 não é bool)")
    else:
        _falhou("IF com condição int deve gerar erro de tipo", f"tipo={tipo}, erros={[str(e) for e in erros]}")



# =-=-=-=-= 6. ERROS DE TIPOS EM EXPRESSÕES ANINHADAS

def testar_erros_aninhados():
    _secao("6. Erros de Tipos em Expressões Aninhadas")

    # Booleano como operando de +
    tipo, erros = _sem_erros(
        ["(", "(", "1", "2", ">", ")", "3", "+", ")"]
    )
    if erros and "booleano" in erros[0].mensagem.lower():
        _ok("Booleano como operando de '+' detectado")
    else:
        _falhou("Booleano em operação aritmética deve gerar erro",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Aninhamento profundo válido: ((3 4 +) (2 5 *) +)
    tipo, erros = _sem_erros(
        ["(", "(", "3", "4", "+", ")", "(", "2", "5", "*", ")", "+", ")"]
    )
    if not erros and tipo == "int":
        _ok("((3 4 +) (2 5 *) +) → int válido")
    else:
        _falhou("Aninhamento válido deve retornar int",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Aninhamento com promoção real: ((3.0 4 +) 2 *)
    tipo, erros = _sem_erros(
        ["(", "(", "3.0", "4", "+", ")", "2", "*", ")"]
    )
    if not erros and tipo == "real":
        _ok("((3.0 4 +) 2 *) → real (promoção em aninhamento)")
    else:
        _falhou("Aninhamento com promoção deve retornar real",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Divisão inteira aninhada com real → erro
    tipo, erros = _sem_erros(
        ["(", "(", "3.0", "4", "+", ")", "2", "/", ")"]
    )
    if erros:
        _ok("Divisão inteira com real aninhado detectada")
    else:
        _falhou("Divisão inteira com real deve gerar erro",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Relacional aninhado: (((3 4 +) 10 >) 1 +) → erro (bool + int)
    tipo, erros = _sem_erros(
        ["(", "(", "(", "3", "4", "+", ")", "10", ">", ")", "1", "+", ")"]
    )
    if erros:
        _ok("bool + int em aninhamento profundo detectado")
    else:
        _falhou("bool + int em aninhamento deve gerar erro",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Triplo aninhamento válido
    tipo, erros = _sem_erros(
        ["(", "(", "(", "1", "2", "+", ")", "(", "3", "4", "*", ")", "+", ")",
         "(", "5", "2", "/", ")", "*", ")"]
    )
    if not erros and tipo == "int":
        _ok("Triplo aninhamento (((1 2+)(3 4*)+)(5 2/)*) → int")
    else:
        _falhou("Triplo aninhamento válido deve retornar int",
                f"tipo={tipo}, erros={[str(e) for e in erros]}")


# =-=-=-=-= 7. CASOS EXTREMOS =-=-=-=-=

def testar_casos_extremos():
    _secao("7. Casos Extremos")

    # Literal inteiro zero
    tipo, erros = _sem_erros(["(", "0", ")"])
    if not erros and tipo == "int":
        _ok("Literal 0 → int")
    else:
        _falhou("Literal 0 deve ser int", f"tipo={tipo}")

    # Literal real 0.0
    tipo, erros = _sem_erros(["(", "0.0", ")"])
    if not erros and tipo == "real":
        _ok("Literal 0.0 → real")
    else:
        _falhou("Literal 0.0 deve ser real", f"tipo={tipo}")

    # Número negativo
    tipo, erros = _sem_erros(["(", "-5", ")"])
    if not erros and tipo == "int":
        _ok("Literal -5 → int")
    else:
        _falhou("Literal -5 deve ser int", f"tipo={tipo}")

    # Número real negativo
    tipo, erros = _sem_erros(["(", "-3.14", ")"])
    if not erros and tipo == "real":
        _ok("Literal -3.14 → real")
    else:
        _falhou("Literal -3.14 deve ser real", f"tipo={tipo}")

    # Identificador só com maiúsculas (válido)
    try:
        from leitor import _tokenizar_linha as tl
        toks = tl("( CONTADOR )", 1)
        if any(t.valor == "CONTADOR" for t in toks):
            _ok("Identificador 'CONTADOR' tokenizado corretamente")
        else:
            _falhou("Identificador 'CONTADOR' não encontrado nos tokens")
    except LexerError as e:
        _falhou("Identificador válido não deve gerar erro", str(e))

    # Aninhamento profundo (5 níveis)
    expr = ["("]
    for _ in range(4):
        expr += ["("]
    expr += ["1", "2", "+"]
    for _ in range(4):
        expr += [")", "1", "+"]
    expr += [")"]
    d = _parsear_linha(expr)
    if d.sucesso:
        arvore = gerarArvore(d)
        tipo, erros = verificarTipos(arvore, TabelaSimbolos(), 1)
        if not erros and tipo == "int":
            _ok("Aninhamento profundo (5 níveis) válido aceito")
        else:
            _falhou("Aninhamento profundo deve ser aceito", f"tipo={tipo}, erros={[str(e) for e in erros]}")
    else:
        _falhou("Aninhamento profundo deve ser parseado", d.mensagem_erro)

    # Operadores relacionais todos
    for op, esperado in [
        (">", "bool"), ("<", "bool"), (">=", "bool"),
        ("<=", "bool"), ("==", "bool"), ("!=", "bool"),
    ]:
        tipo, erros = _sem_erros(["(", "10", "5", op, ")"])
        if not erros and tipo == esperado:
            _ok(f"10 {op} 5 → {esperado}")
        else:
            _falhou(f"10 {op} 5 deve retornar {esperado}", f"tipo={tipo}")

    # Todos os operadores aritméticos básicos com int
    for op, esperado in [("+", "int"), ("-", "int"), ("*", "int"),
                         ("/", "int"), ("%", "int")]:
        tipo, erros = _sem_erros(["(", "10", "4", op, ")"])
        if not erros and tipo == esperado:
            _ok(f"10 {op} 4 → {esperado}")
        else:
            _falhou(f"10 {op} 4 deve retornar {esperado}",
                    f"tipo={tipo}, erros={[str(e) for e in erros]}")

    # Inferência de tipo de literal: int vs real
    assert _eh_int_literal("42"), "42 deve ser int"
    assert _eh_int_literal("-7"), "-7 deve ser int"
    assert not _eh_int_literal("3.14"), "3.14 não deve ser int"
    assert _eh_real_literal("3.14"), "3.14 deve ser real"
    assert _eh_real_literal("-0.5"), "-0.5 deve ser real"
    assert not _eh_real_literal("42"), "42 não deve ser real"
    _ok("Funções _eh_int_literal e _eh_real_literal corretas")


# =-=-=-=-= PONTO DE ENTRADA =-=-=-=-=

def main():
    print("\n" + "═-" * 27)
    print("  TESTES — Analisador Semântico Fase 3")
    print("  RA2 16 | Isabella Barbosa de Brito")
    print("═-" * 27)

    testar_erros_lexicos()
    testar_erros_sintaticos()
    testar_erros_semanticos()
    testar_controle_valido()
    testar_erros_controle()
    testar_erros_aninhados()
    testar_casos_extremos()

    total = _PASS + _FAIL
    print(f"\n{'=-'*27}")
    print(f"  RESULTADO FINAL: {_PASS}/{total} testes passaram")
    if _FAIL == 0:
        print(f"  Todos os {total} testes passaram!")
    else:
        print(f"   {_FAIL} teste(s) falharam:")
        for e in _ERROS_DETALHADOS:
            print(f"    {e}")
    print("═-" * 27)

    return 0 if _FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
