# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

import sys
from modelos import Gramatica, EPSILON, END_MARKER

# Helpers internos — NULLABLE, FIRST, FOLLOW, tabela
def _todos_nullable(
    prod: list[str],
    nullable: set[str],
    nao_terminais: set[str],
) -> bool:
    for sym in prod:
        if sym in nao_terminais:
            if sym not in nullable:
                return False
        else:
            return False       
    return True


def _calcular_nullable(g: Gramatica) -> None:
    changed = True
    while changed:
        changed = False
        for A, producoes in g.regras.items():
            if A in g.nullable:
                continue
            for prod in producoes:
                if not prod or (len(prod) == 1 and prod[0] == EPSILON):
                    g.nullable.add(A)
                    changed = True
                    break
                if _todos_nullable(prod, g.nullable, g.nao_terminais):
                    g.nullable.add(A)
                    changed = True
                    break

#Calcula FIRST de uma sequência de símbolos
def _first_of_sequence(seq: list[str], g: Gramatica) -> set[str]:
    result: set[str] = set()
    all_nullable = True

    for sym in seq:
        if sym in g.terminais:
            result.add(sym)
            all_nullable = False
            break
        if sym in g.nao_terminais:
            result.update(g.first.get(sym, set()) - {EPSILON})
            if sym not in g.nullable:
                all_nullable = False
                break

    if all_nullable:
        result.add(EPSILON)
    return result

#Calcula os conjuntos FIRST de todos os não-terminais iterativamente.
def _calcular_first(g: Gramatica) -> None:
    for A in g.nao_terminais:
        g.first[A] = set()

    changed = True
    while changed:
        changed = False
        for A, producoes in g.regras.items():
            for prod in producoes:
                for i, Xi in enumerate(prod):
                    if Xi in g.terminais:
                        if Xi not in g.first[A]:
                            g.first[A].add(Xi)
                            changed = True
                        break
                    if Xi in g.nao_terminais:
                        novos = g.first[Xi] - {EPSILON}
                        antes = len(g.first[A])
                        g.first[A].update(novos)
                        if len(g.first[A]) > antes:
                            changed = True
                        if Xi not in g.nullable:
                            break
                    # se nullable, continua para o próximo símbolo
                    if i == len(prod) - 1:
                        if EPSILON not in g.first[A]:
                            g.first[A].add(EPSILON)
                            changed = True


def _calcular_follow(g: Gramatica) -> None:
    for A in g.nao_terminais:
        g.follow[A] = set()

    g.follow[g.simbolo_inicial].add(END_MARKER)  # regra 1

    changed = True
    while changed:
        changed = False
        for A, producoes in g.regras.items():
            for prod in producoes:
                for i, B in enumerate(prod):
                    if B not in g.nao_terminais:
                        continue

                    beta = prod[i + 1:]        

                    if beta:
                        first_beta = _first_of_sequence(beta, g)
                        antes = len(g.follow[B])
                        g.follow[B].update(first_beta - {EPSILON})  
                        if len(g.follow[B]) > antes:
                            changed = True

                        if EPSILON in first_beta:                   
                            antes = len(g.follow[B])
                            g.follow[B].update(g.follow[A])
                            if len(g.follow[B]) > antes:
                                changed = True
                    else:                                          
                        antes = len(g.follow[B])
                        g.follow[B].update(g.follow[A])
                        if len(g.follow[B]) > antes:
                            changed = True

# Preenche a tabela LL(1)
def _construir_tabela_ll1(g: Gramatica) -> None:
    for A, producoes in g.regras.items():
        for prod in producoes:
            first_prod = _first_of_sequence(prod, g)

            for t in first_prod:
                if t != EPSILON and t in g.terminais:
                    chave = (A, t)
                    if chave in g.tabela_ll1:
                        print(f"CONFLITO LL(1): ({A}, {t})", file=sys.stderr)
                    g.tabela_ll1[chave] = prod

            if EPSILON in first_prod:
                for t in g.follow[A]:
                    if t in g.terminais or t == END_MARKER:
                        chave = (A, t)
                        if chave in g.tabela_ll1:
                            print(f"CONFLITO LL(1): ({A}, {t})", file=sys.stderr)
                        g.tabela_ll1[chave] = prod

# Ordem para os não-terminais para exibição nos arquivos gerados
_ORDEM_NT = ["P", "CORPO", "CORPO'", "E", "E_ARITIMETICO", "E_ESPECIAL", "OP"]

# Converte uma produção em string legível ('epsilon' para produções vazias)
def _prod_str(prod: list[str]) -> str:
    if not prod or (len(prod) == 1 and prod[0] == EPSILON):
        return "epsilon"
    return " ".join(prod)

#Gera arquivos de documentacao separados (um por entregavel):
def salvarAnaliseGramatica(g: Gramatica) -> None:
    terminais_ord = sorted(g.terminais)

    # =-=-=-=-= gramatica.md =-=-=-=-= 
    with open("gramatica.md", "w", encoding="utf-8") as f:
        f.write("# Gramatica da Linguagem (EBNF)\n\n")
        for nt in _ORDEM_NT:
            if nt not in g.regras:
                continue
            producoes = g.regras[nt]
            espaco = " " * len(nt)
            for idx, prod in enumerate(producoes):
                prefixo = f"{nt} -> " if idx == 0 else f"{espaco} | "
                f.write(f"{prefixo}{_prod_str(prod)}\n")
            f.write("\n")
    print("Gramatica salva em: gramatica.md")

    # =-=-=-=-= first_follow.md =-=-=-=-=
    with open("first_follow.md", "w", encoding="utf-8") as f:
        f.write("# Conjuntos FIRST e FOLLOW\n\n")

        f.write("## Conjunto NULLABLE\n\n```\n")
        f.write("NULLABLE = { " + " ".join(sorted(g.nullable)) + " }\n")
        f.write("```\n\n")

        f.write("## Conjuntos FIRST\n\n```\n")
        for nt in _ORDEM_NT:
            if nt not in g.first:
                continue
            f.write(f"FIRST({nt}) = {{ {' '.join(sorted(g.first[nt]))} }}\n")
        f.write("```\n\n")

        f.write("## Conjuntos FOLLOW\n\n```\n")
        for nt in _ORDEM_NT:
            if nt not in g.follow:
                continue
            f.write(f"FOLLOW({nt}) = {{ {' '.join(sorted(g.follow[nt]))} }}\n")
        f.write("```\n")
    print("FIRST e FOLLOW salvos em: first_follow.md")

    # =-=-=-=-= tabela_ll1.md =-=-=-=-=
    with open("tabela_ll1.md", "w", encoding="utf-8") as f:
        f.write("# Tabela de Analise LL(1)\n\n")
        f.write("| Nao-Terminal |")
        for t in terminais_ord:
            # Escapar o símbolo | para não conflitar com separador de coluna Markdown
            t_display = "&#124;" if t == "|" else t
            f.write(f" {t_display} |")
        f.write(" $ |\n")

        f.write("|--------------|")
        for _ in terminais_ord:
            f.write("------|")
        f.write("------|\n")

        for nt in _ORDEM_NT:
            f.write(f"| {nt} |")
            for t in terminais_ord:
                chave = (nt, t)
                if chave in g.tabela_ll1:
                    prod_str_val = _prod_str(g.tabela_ll1[chave])
                    # Escapar | nas produções também
                    prod_str_val = prod_str_val.replace("|", "&#124;")
                    f.write(f" {nt} -> {prod_str_val} |")
                else:
                    f.write("  |")
            chave_fim = (nt, END_MARKER)
            if chave_fim in g.tabela_ll1:
                prod_str_val = _prod_str(g.tabela_ll1[chave_fim])
                # Escapar | nas produções também
                prod_str_val = prod_str_val.replace("|", "&#124;")
                f.write(f" {nt} -> {prod_str_val} |\n")
            else:
                f.write("  |\n")
    print("Tabela LL(1) salva em: tabela_ll1.md")

# Gramatica preenchida para uso pelo parser.
def construirGramatica() -> Gramatica:
    g = Gramatica()
    g.simbolo_inicial = "P"

    # =-=-=-=-=-=- Regras de produção =-=-=-=-=-
    g.regras["P"]             = [["(", "CORPO", ")"]]
    g.regras["CORPO"]         = [["E", "CORPO'"]]
    g.regras["CORPO'"]        = [["E", "CORPO'"], [EPSILON]]
    g.regras["E"]             = [["E_ARITIMETICO"], ["E_ESPECIAL"], ["OP"]]
    g.regras["E_ARITIMETICO"] = [["num"], ["P"]]
    g.regras["E_ESPECIAL"]    = [["var"], ["res"], ["if"], ["for"]]
    g.regras["OP"]            = [
        ["+" ], ["-" ], ["*" ], ["%" ], ["/" ], ["|"],
        ["^" ], [">" ], ["<" ], [">="], ["<="], ["=="], ["!="],
    ]

    # =-=-=-=-=-=- Coleta automática de não-terminais e terminais =-=-=-=-=-
    for nt in g.regras:
        g.nao_terminais.add(nt)

    for producoes in g.regras.values():
        for prod in producoes:
            for sym in prod:
                if sym not in g.nao_terminais and sym != EPSILON:
                    g.terminais.add(sym)

    # =-=-=-=-=-=- Cálculo dos conjuntos e tabela =-=-=-=-=-
    _calcular_nullable(g)
    _calcular_first(g)
    _calcular_follow(g)
    _construir_tabela_ll1(g)

    # =-=-=-=-=-=- Documentação =-=-=-=-=-
    salvarAnaliseGramatica(g)

    print("\n=-=-=-=-=-= GRAMATICA CONSTRUIDA =-=-=-=-=")
    print(f"Nao-terminais : {len(g.nao_terminais)}")
    print(f"Terminais     : {len(g.terminais)}")
    print(f"Nullable      : {{ {' '.join(sorted(g.nullable))} }}")

    return g
