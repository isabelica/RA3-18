# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

import sys
import os

from leitor       import lerArquivo, tokens_para_strings
from gramatica    import construirGramatica
from analisador   import parsear
from arvore       import gerarArvore, imprimirArvore
from semantico    import (TabelaSimbolos, construirTabelaSimbolos,
                          verificarTipos, gerarArvoreAtribuida)
from documentacao import (salvarArvoreJSON, salvarArvoreMarkdown,
                          salvarTabelaSimbolos, salvarErrosSemanticos,
                          salvarJulgamentoTipos)
from assembly     import gerarAssembly, salvarAssembly


def _limpar_artefatos():
    # Remove arquivos de execuções anteriores para não acumular
    for f in ("arvore_sintatica.md", "erros_semanticos.md",
              "tabela_simbolos.md", "julgamento_tipos.md"):
        if os.path.exists(f): os.remove(f)


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: python AnalisadorSemantico.py <arquivo.txt>", file=sys.stderr)
        return 1

    arquivo = sys.argv[1]
    _limpar_artefatos()

    print(f"\n{'='*55}")
    print(f"  Arquivo: {arquivo}")
    print(f"{'='*55}")

    
    # =-=-=-=-= 1. LÉXICO — lê tokens, remove comentários *{ }* =-=-=-=-=
    
    print("\n[1/5] Análise Léxica...")
    try:
        linhas_token_obj, erros_lexicos = lerArquivo(arquivo)
    except FileNotFoundError as e:
        print(f"  ERRO: {e}", file=sys.stderr)
        return 1

    if erros_lexicos:
        print(f"  {len(erros_lexicos)} erro(s) léxico(s):")
        for e in erros_lexicos:
            print(f"    {e}", file=sys.stderr)

    linhas_str = tokens_para_strings(linhas_token_obj)
    print(f"  Linhas válidas carregadas: {len(linhas_str)}")
    for i, toks in enumerate(linhas_str, 1):
        print(f"    L{i}: {' '.join(toks)}")

    # =-=-=-=-= 2. SINTÁTICO — parser LL(1) da Fase 2 =-=-=-=-=
    print("\n[2/5] Análise Sintática LL(1)...")
    gramatica = construirGramatica()

    arvores_validas = []   # (NoArvore, numero_linha)
    sucessos = falhas = 0

    for i, tokens in enumerate(linhas_str, 1):
        derivacao = parsear(tokens, gramatica)
        if not derivacao.sucesso:
            print(f"  ERRO SINTÁTICO [Linha {i}]: {derivacao.mensagem_erro}",
                  file=sys.stderr)
            falhas += 1
        else:
            arvore = gerarArvore(derivacao)
            if arvore:
                arvores_validas.append((arvore, i))
                sucessos += 1

    print(f"  Sucessos: {sucessos}  |  Falhas: {falhas}")

    if not arvores_validas:
        print("  Nenhuma linha válida. Encerrando.", file=sys.stderr)
        salvarErrosSemanticos([])
        return 1

    # =-=-=-=-= 3. SEMÂNTICO — tabela de símbolos + verificação de tipos =-=-=-=-=
    print("\n[3/5] Análise Semântica...")

    tabela = TabelaSimbolos()
    todos_erros_sem = []
    arvores_sem_erro = []   # para geração do Assembly

    for arvore, nl in arvores_validas:
        tipo, erros = verificarTipos(arvore, tabela, nl)
        gerarArvoreAtribuida(arvore, tabela)
        tabela.registrar_resultado(tipo)
        todos_erros_sem.extend(erros)

        if erros:
            for e in erros:
                print(f"  {e}", file=sys.stderr)
        else:
            arvores_sem_erro.append((arvore, nl))

    if not todos_erros_sem:
        print("  Semântica: Sem erros")
    else:
        print(f"  Semântica: {len(todos_erros_sem)} erro(s) encontrado(s)")

    # =-=-=-=-= 4. ARTEFATOS — árvores, tabela, relatórios =-=-=-=-=
    print("\n[4/5] Gerando artefatos de documentação...")

    for arvore, nl in arvores_validas:
        salvarArvoreJSON(arvore, nl)
        salvarArvoreMarkdown(arvore, nl)

    salvarTabelaSimbolos(tabela)
    salvarErrosSemanticos(todos_erros_sem)
    salvarJulgamentoTipos()

    # =-=-=-=-= 5. ASSEMBLY — só para linhas sem erros semânticos =-=-=-=-=
    print("\n[5/5] Geração de Assembly ARMv7...")

    # Determina número do arquivo a partir do nome
    base = os.path.splitext(os.path.basename(arquivo))[0]
    num = ''.join(filter(str.isdigit, base)) or "1"
    num_arq = int(num)

    if not arvores_sem_erro:
        print("  Assembly NÃO gerado: todas as linhas têm erros semânticos.",
              file=sys.stderr)
    elif todos_erros_sem:
        n_ok = len(arvores_sem_erro)
        n_total = len(arvores_validas)
        print(f"    {n_total - n_ok} linha(s) omitida(s) por erros semânticos.")
        codigo = gerarAssembly(arvores_sem_erro, num_arq)
        salvarAssembly(codigo, num_arq)
    else:
        codigo = gerarAssembly(arvores_validas, num_arq)
        salvarAssembly(codigo, num_arq)

    # =-=-=-=-= RESUMO =-=-=-=-=

    print(f"\n{'='*55}")
    print("RESUMO FINAL")
    print(f"{'='*55}")
    print(f"  Arquivo analisado  : {arquivo}")
    print(f"  Erros léxicos      : {len(erros_lexicos)}")
    print(f"  Erros sintáticos   : {falhas}")
    print(f"  Erros semânticos   : {len(todos_erros_sem)}")
    print(f"  Linhas com Assembly: {len(arvores_sem_erro)}")
    print(f"\nArquivos gerados:")
    print(f"  arvore_sintatica.md      — árvore atribuída (todas as linhas)")
    print(f"  arvore_linha_N.json      — JSON por linha")
    print(f"  tabela_simbolos.md       — variáveis, tipos, linhas de uso")
    print(f"  erros_semanticos.md      — relatório de erros")
    print(f"  julgamento_tipos.md      — regras em cálculo de sequentes")
    if arvores_sem_erro:
        print(f"  programa_{num_arq}.s          — Assembly ARMv7 (double IEEE 754)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
