# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from modelos import Gramatica, Derivacao, NoArvore, EPSILON, END_MARKER

_OPERADORES: frozenset[str] = frozenset({
    "+", "-", "*", "/", "|", "%", "^",
    ">", "<", ">=", "<=", "==", "!=",
})

_KEYWORDS: dict[str, str] = {
    "RES": "res",
    "IF":  "if",
    "FOR": "for",
}


def mapear_token_para_terminal(token: str) -> str:
    # =-=-=-=-= Mapeia token para terminal da gramátic =-=-=-=-=
    if not token:
        return token

    if token[0].isdigit() or (
        token[0] == '-' and len(token) > 1 and token[1].isdigit()
    ):
        return "num"

    if token in _OPERADORES:
        return token
    if token in {"(", ")"}:
        return token
    if token in _KEYWORDS:
        return _KEYWORDS[token]
    if token[0].isupper():
        return "var"

    return token

def _producao_para_string(prod: list[str]) -> str:
    if not prod or (len(prod) == 1 and prod[0] == EPSILON):
        return "epsilon"
    return " ".join(prod)


def parsear(tokens: list[str], gramatica: Gramatica) -> Derivacao:
    
    derivacao = Derivacao()
    if not tokens:
        derivacao.sucesso = False
        derivacao.mensagem_erro = "Entrada vazia"
        return derivacao

    # Pilha: cada elemento é (símbolo: str, nó: NoArvore)
    raiz = NoArvore(gramatica.simbolo_inicial, eh_terminal=False)
    derivacao.raiz = raiz
    pilha: list[tuple[str, NoArvore]] = [(gramatica.simbolo_inicial, raiz)]

    indice: int = 0
    derivacao.passos.append(gramatica.simbolo_inicial)  # sentença inicial

    while pilha:
        simbolo_topo, no_topo = pilha.pop()

        # Token e terminal correntes
        token_atual    = tokens[indice] if indice < len(tokens) else END_MARKER
        terminal_atual = mapear_token_para_terminal(token_atual)

        # =-=-=-=-= Caso 1: topo é terminal =-=-=-=-=
        if simbolo_topo in gramatica.terminais or simbolo_topo == END_MARKER:
            if simbolo_topo == terminal_atual:
                if simbolo_topo != END_MARKER:
                    no_topo.simbolo     = token_atual   # valor real do token
                    no_topo.eh_terminal = True
                    indice += 1
            else:
                derivacao.sucesso = False
                derivacao.mensagem_erro = (
                    f"Erro sintatico: esperado '{simbolo_topo}' "
                    f"mas encontrado '{token_atual}' na posicao {indice}"
                )
                return derivacao

        # =-=-=-=-= Caso 2: topo é não-terminal =-=-=-=-=
        elif simbolo_topo in gramatica.nao_terminais:
            chave = (simbolo_topo, terminal_atual)

            if chave not in gramatica.tabela_ll1:
                derivacao.sucesso = False
                derivacao.mensagem_erro = (
                    f"Erro sintatico: nao ha producao para "
                    f"({simbolo_topo}, {terminal_atual}) na posicao {indice}"
                )
                return derivacao

            producao = gramatica.tabela_ll1[chave]
            derivacao.passos.append(
                f"{simbolo_topo} -> {_producao_para_string(producao)}"
            )

            if not (len(producao) == 1 and producao[0] == EPSILON):
                filhos: list[NoArvore] = []
                for sim in producao:
                    eh_term = sim in gramatica.terminais
                    filho = NoArvore(sim, eh_terminal=eh_term)
                    filhos.append(filho)
                    no_topo.filhos.append(filho)

                # ordem inversa → o primeiro símbolo fica no topo da pilha
                for filho in reversed(filhos):
                    pilha.append((filho.simbolo, filho))

        # =-=-=-=-= Caso 3: símbolo desconhecido =-=-=-=-=
        else:
            derivacao.sucesso = False
            derivacao.mensagem_erro = (
                f"Erro interno: simbolo desconhecido '{simbolo_topo}'"
            )
            return derivacao

    if indice < len(tokens):
        derivacao.sucesso = False
        derivacao.mensagem_erro = (
            "Erro sintatico: tokens extras apos analise completa"
        )
        return derivacao

    derivacao.sucesso = True
    return derivacao
