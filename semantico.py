# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from __future__ import annotations
from modelos import NoArvore


# =-=-=-=-= Estruturas de dados =-=-=-=-=

class Simbolo:
    def __init__(self, nome: str, tipo: str, linha_def: int):
        self.nome      = nome
        self.tipo      = tipo
        self.linha_def = linha_def
        self.linhas_uso: list[int] = []
        self.inicializado = True


class TabelaSimbolos:
    def __init__(self):
        self._tabela: dict[str, Simbolo] = {}
        self._resultados: list[str] = []   # tipo de cada linha processada

    def declarar(self, nome: str, tipo: str, linha: int) -> tuple:
        # Retorna (ok: bool, msg: str)
        if nome in self._tabela:
            existente = self._tabela[nome]
            if existente.tipo != tipo:
                return False, (
                    f"Redefinição incompatível: '{nome}' já declarada como "
                    f"'{existente.tipo}', tentativa de reatribuir como '{tipo}'"
                )
            # Reatribuição válida — mantém linha_def original
            return True, ""
        self._tabela[nome] = Simbolo(nome, tipo, linha)
        return True, ""

    def buscar(self, nome: str):
        return self._tabela.get(nome)

    def registrar_uso(self, nome: str, linha: int):
        s = self._tabela.get(nome)
        if s and linha not in s.linhas_uso:
            s.linhas_uso.append(linha)

    def registrar_resultado(self, tipo: str):
        self._resultados.append(tipo)

    def tipo_resultado(self, n: int) -> str:
        # Tipo do resultado N linhas atrás (1-indexado)
        idx = len(self._resultados) - n
        if 0 <= idx < len(self._resultados):
            return self._resultados[idx]
        return "desconhecido"

    def existe_resultado(self, n: int) -> bool:
        idx = len(self._resultados) - n
        return 0 <= idx < len(self._resultados)

    def todos_simbolos(self) -> list:
        return list(self._tabela.values())


class ErroSemantico:
    def __init__(self, linha: int, mensagem: str):
        self.linha    = linha
        self.mensagem = mensagem

    def __str__(self):
        return f"ERRO SEMÂNTICO [Linha {self.linha}]: {self.mensagem}"


# =-=-=-=-= Regras de tipo =-=-=-=-=

def _promover(t1: str, t2: str) -> str:
    #Promoção numérica: int + real → real; int + int → int.
    if t1 == "real" or t2 == "real":
        return "real"
    if t1 == "int" and t2 == "int":
        return "int"
    return "erro"


def _compativel_numerico(t: str) -> bool:
    return t in ("int", "real")


# =-=-=-=-= Inferência de tipo da árvore =-=-=-=-=

def inferir_tipo(no: NoArvore, tabela: TabelaSimbolos,
                 erros: list, linha_atual: int) -> str:
    # Percorre a subárvore e retorna o tipo inferido, anotando no.tipo

    if no is None:
        return "erro"

    # =-=-=-=-= Terminal =-=-=-=-=
    if no.eh_terminal:
        s = no.simbolo

        # Número literal
        if _eh_int_literal(s):
            no.tipo = "int"
            return "int"
        if _eh_real_literal(s):
            no.tipo = "real"
            return "real"

        # Variável (identificador)
        if s and s[0].isupper() and s not in ("IF", "FOR", "RES"):
            sim = tabela.buscar(s)
            if sim is None:
                no.tipo = "real"
                return "real"
            tabela.registrar_uso(s, linha_atual)
            no.tipo = sim.tipo
            return sim.tipo

        # Operadores e keywords — tipo neutro
        no.tipo = "op"
        return "op"

    # =-=-=-=-= Não-terminal — desce recursivamente =-=-=-=-=
    simbolo = no.simbolo

    if simbolo == "P":
        tipo = _inferir_p(no, tabela, erros, linha_atual)
        no.tipo = tipo
        return tipo

    if simbolo == "CORPO":
        tipo = _inferir_corpo(no, tabela, erros, linha_atual)
        no.tipo = tipo
        return tipo

    if simbolo in ("CORPO'", "E", "E_ARITIMETICO", "E_ESPECIAL"):
        # Propaga o tipo do único filho relevante
        for filho in no.filhos:
            t = inferir_tipo(filho, tabela, erros, linha_atual)
            if t not in ("op", "epsilon"):
                no.tipo = t
                return t
        no.tipo = "epsilon"
        return "epsilon"

    if simbolo == "OP":
        # Operador — tipo anotado depois pelo contexto
        no.tipo = "op"
        return "op"

    # Fallback: desce
    for filho in no.filhos:
        inferir_tipo(filho, tabela, erros, linha_atual)
    no.tipo = "?"
    return "?"


def _inferir_p(no: NoArvore, tabela: TabelaSimbolos,
               erros: list, linha: int) -> str:
    # Infere tipo do nó P (expressão parentizada)
    # Coleta elementos diretos (filhos não-terminais relevantes e folhas)
    elementos = _elementos_corpo(no)
    if not elementos:
        return "epsilon"

    ultimo_tipo, ultimo_val = elementos[-1]

    # =-=-=-=-= (V MEM) =-=-=-=-=
    if ultimo_tipo == "var" and len(elementos) == 2:
        tipo_val = _tipo_de_elemento(elementos[0], tabela, erros, linha)
        if tipo_val == "bool":
            erros.append(ErroSemantico(linha,
                f"MEM não pode armazenar valor booleano em '{ultimo_val}'"))
            return "erro"
        ok, msg = tabela.declarar(ultimo_val, tipo_val, linha)
        if not ok:
            erros.append(ErroSemantico(linha, msg))
            return "erro"
        return tipo_val

    # =-=-=-=-= (MEM) =-=-=-=-=
    if ultimo_tipo == "var" and len(elementos) == 1:
        sim = tabela.buscar(ultimo_val)
        if sim is None:
            # Variável não inicializada: retorna 0.0 (real), conforme enunciado pág. 758
            tabela.registrar_uso(ultimo_val, linha)
            return "real"
        tabela.registrar_uso(ultimo_val, linha)
        return sim.tipo

    # =-=-=-=-= (N RES) =-=-=-=-=
    if ultimo_tipo == "kw" and ultimo_val == "RES":
        if len(elementos) < 2:
            erros.append(ErroSemantico(linha, "RES sem argumento N"))
            return "erro"
        tipo0 = _tipo_de_elemento(elementos[0], tabela, erros, linha)
        if tipo0 != "int":
            erros.append(ErroSemantico(linha,
                f"RES requer N inteiro, encontrado '{tipo0}'"))
            return "erro"
        try:
            n = int(float(elementos[0][1]))
        except (ValueError, TypeError):
            n = 0
        if not tabela.existe_resultado(n):
            erros.append(ErroSemantico(linha,
                f"RES({n}) referencia linha inexistente"))
            return "erro"
        return tabela.tipo_resultado(n)

    # =-=-=-=-= (IF) =-=-=-=-=
    if ultimo_tipo == "kw" and ultimo_val == "IF":
        return _inferir_if(elementos, tabela, erros, linha)

    # =-=-=-=-= (FOR) =-=-=-=-=
    if ultimo_tipo == "kw" and ultimo_val == "FOR":
        return _inferir_for(elementos, tabela, erros, linha)

    # =-=-=-=-= Expressão aritmética/relacional =-=-=-=-=
    if ultimo_tipo == "op":
        return _inferir_operacao(elementos, tabela, erros, linha)

    # Expressão simples (um operando)
    return _tipo_de_elemento(elementos[0], tabela, erros, linha)


def _inferir_corpo(no: NoArvore, tabela: TabelaSimbolos,
                   erros: list, linha: int) -> str:
    # Delega ao nó P acima (o CORPO é sempre filho de P).
    for filho in no.filhos:
        t = inferir_tipo(filho, tabela, erros, linha)
        if t not in ("op", "epsilon"):
            return t
    return "epsilon"


def _inferir_operacao(elementos: list, tabela: TabelaSimbolos,
                       erros: list, linha: int) -> str:
    op = elementos[-1][1]
    tipos_operandos = [_tipo_de_elemento(e, tabela, erros, linha)
                       for e in elementos[:-1]]

    if len(tipos_operandos) < 2:
        return tipos_operandos[0] if tipos_operandos else "erro"

    t1, t2 = tipos_operandos[0], tipos_operandos[1]

    # Operadores relacionais → bool
    if op in ('>', '<', '>=', '<=', '==', '!='):
        if not (_compativel_numerico(t1) and _compativel_numerico(t2)):
            erros.append(ErroSemantico(linha,
                f"Operador '{op}' requer operandos numéricos, encontrado '{t1}' e '{t2}'"))
            return "erro"
        return "bool"

    # Operadores aritméticos
    if op == '/':
        # Divisão inteira — exige ambos int
        if t1 != "int" or t2 != "int":
            erros.append(ErroSemantico(linha,
                f"Operador '/' (divisão inteira) requer ambos int, encontrado '{t1}' e '{t2}'"))
            return "erro"
        return "int"

    if op == '%':
        if t1 != "int" or t2 != "int":
            erros.append(ErroSemantico(linha,
                f"Operador '%' requer ambos int, encontrado '{t1}' e '{t2}'"))
            return "erro"
        return "int"

    if op == '|':
        # Divisão real — aceita int e real
        if not (_compativel_numerico(t1) and _compativel_numerico(t2)):
            erros.append(ErroSemantico(linha,
                f"Operador '|' requer operandos numéricos, encontrado '{t1}' e '{t2}'"))
            return "erro"
        return "real"

    if op == '^':
        if not _compativel_numerico(t1):
            erros.append(ErroSemantico(linha,
                f"Operador '^' requer base numérica, encontrado '{t1}'"))
            return "erro"
        if t2 != "int":
            erros.append(ErroSemantico(linha,
                f"Operador '^' requer expoente inteiro, encontrado '{t2}'"))
            return "erro"
        return t1

    # +, -, *
    if t1 == "bool" or t2 == "bool":
        erros.append(ErroSemantico(linha,
            f"Operador '{op}' não aceita booleanos, encontrado '{t1}' e '{t2}'"))
        return "erro"
    resultado = _promover(t1, t2)
    if resultado == "erro":
        erros.append(ErroSemantico(linha,
            f"Tipos incompatíveis para '{op}': '{t1}' e '{t2}'"))
    return resultado


def _inferir_if(elementos: list, tabela: TabelaSimbolos,
                erros: list, linha: int) -> str:
    # IF: (cond then else IF) — 4 elementos (3 operandos + IF)
    operandos = [e for e in elementos if e[0] != "kw" or e[1] != "IF"]
    if len(operandos) < 1:
        erros.append(ErroSemantico(linha, "IF sem condição"))
        return "erro"
    t_cond = _tipo_de_elemento(operandos[0], tabela, erros, linha)
    if t_cond != "bool":
        erros.append(ErroSemantico(linha,
            f"Condição do IF deve ser bool, encontrado '{t_cond}'"))
        return "erro"
    if len(operandos) >= 3:
        t_then = _tipo_de_elemento(operandos[1], tabela, erros, linha)
        t_else = _tipo_de_elemento(operandos[2], tabela, erros, linha)
        if t_then != t_else:
            erros.append(ErroSemantico(linha,
                f"Ramos do IF com tipos diferentes: então='{t_then}', senão='{t_else}'"))
            return "erro"
        return t_then
    elif len(operandos) >= 2:
        return _tipo_de_elemento(operandos[1], tabela, erros, linha)
    return "bool"


def _inferir_for(elementos: list, tabela: TabelaSimbolos,
                 erros: list, linha: int) -> str:
    operandos = [e for e in elementos if e[0] != "kw" or e[1] != "FOR"]
    if not operandos:
        erros.append(ErroSemantico(linha, "FOR sem condição"))
        return "erro"
    t_cond = _tipo_de_elemento(operandos[0], tabela, erros, linha)
    if t_cond != "bool":
        erros.append(ErroSemantico(linha,
            f"Condição do FOR deve ser bool, encontrado '{t_cond}'"))
        return "erro"
    if len(operandos) >= 2:
        return _tipo_de_elemento(operandos[1], tabela, erros, linha)
    return "bool"


def _tipo_de_elemento(elem: tuple, tabela: TabelaSimbolos,
                       erros: list, linha: int) -> str:
    tipo_elem, val = elem
    if tipo_elem == "num":
        if _eh_int_literal(val):
            return "int"
        return "real"
    if tipo_elem == "var":
        sim = tabela.buscar(val)
        if sim is None:
            return "real"
        tabela.registrar_uso(val, linha)
        return sim.tipo
    if tipo_elem == "no":
        # Subexpressão: nó P
        return _inferir_p(val, tabela, erros, linha)
    if tipo_elem == "kw":
        return "kw"
    return "erro"


def _elementos_corpo(no_p: NoArvore) -> list:
    # Extrai elementos diretos de um nó P como (tipo, valor)
    elementos = []

    def visitar(no: NoArvore, prof: int):
        if no.simbolo == "P" and prof > 0:
            elementos.append(("no", no))
            return
        if no.eh_terminal:
            s = no.simbolo
            if s in ("(", ")"):
                return
            if _eh_int_literal(s) or _eh_real_literal(s):
                elementos.append(("num", s))
            elif s in ('+', '-', '*', '/', '|', '%', '^',
                       '>', '<', '>=', '<=', '==', '!='):
                elementos.append(("op", s))
            elif s in ("IF", "FOR", "RES"):
                elementos.append(("kw", s))
            elif s and s[0].isupper():
                elementos.append(("var", s))
            return
        for filho in no.filhos:
            visitar(filho, prof + 1)

    for filho in no_p.filhos:
        visitar(filho, 1)
    return elementos


def _eh_int_literal(s: str) -> bool:
    try:
        int(s)
        return True
    except (ValueError, TypeError):
        return False


def _eh_real_literal(s: str) -> bool:
    try:
        float(s)
        return '.' in str(s)
    except (ValueError, TypeError):
        return False


# =-=-=-=-= Anotação da árvore =-=-=-=-=
def anotar_arvore(no: NoArvore, tipo_contexto: str = None, tabela: object = None) -> None:
    if not hasattr(no, 'tipo') or no.tipo is None:
        no.tipo = "?"
    
    if no.eh_terminal:
        s = no.simbolo
        if _eh_int_literal(s):
            no.tipo = "int"
        elif _eh_real_literal(s):
            no.tipo = "real"
        elif s in ('+', '-', '*', '/', '|', '%', '^', '>', '<', '>=', '<=', '==', '!=',
                   '(', ')', 'IF', 'FOR', 'RES'):
            no.tipo = ""
        elif s and s[0].isupper() and tabela is not None:
            sim = tabela.buscar(s) if hasattr(tabela, 'buscar') else None
            if sim:
                no.tipo = sim.tipo
            else:
                no.tipo = tipo_contexto or "?"
        elif s and s[0].isupper():
            # Sem tabela, usa contexto
            no.tipo = tipo_contexto or "?"
        else:
            no.tipo = ""
    else:
        # Não-terminal
        if no.simbolo == "OP":
            no.tipo = ""
        elif no.simbolo == "CORPO'" and not no.filhos:
            no.tipo = ""
        elif no.tipo in ("?", None):
            no.tipo = tipo_contexto or "?"
    
    tipo_para_filhos = no.tipo if no.tipo not in (None, "?", "") else tipo_contexto
    for filho in no.filhos:
        anotar_arvore(filho, tipo_para_filhos, tabela)


def construirTabelaSimbolos(arvore: NoArvore, tabela: TabelaSimbolos,
                             linha: int) -> list:
    erros = []
    inferir_tipo(arvore, tabela, erros, linha)
    return erros


def verificarTipos(arvore: NoArvore, tabela: TabelaSimbolos,
                   linha: int) -> tuple:
    # Verifica tipos e retorna (tipo_resultado: str, erros: list)
    erros = []
    tipo = inferir_tipo(arvore, tabela, erros, linha)
    anotar_arvore(arvore, tipo)
    return tipo, erros


def gerarArvoreAtribuida(arvore: NoArvore, tabela: object = None) -> None:
    # Garante que todos os nós têm .tipo definido.
    anotar_arvore(arvore, tabela=tabela)
