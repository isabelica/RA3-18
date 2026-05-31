# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from __future__ import annotations
import json
from typing import Optional
from modelos import NoArvore, Derivacao

#Devolve a raiz da arvore sintatica construida durante o parsing.
def gerarArvore(derivacao: Derivacao) -> Optional[NoArvore]:
    if not derivacao or not derivacao.sucesso:
        return None
    return derivacao.raiz

#Imprime a árvore com indentação recursiva.
def imprimirArvore(no: Optional[NoArvore], nivel: int = 0) -> None:
    if no is None:
        return
    sufixo = " (terminal)" if no.eh_terminal else ""
    print("  " * nivel + no.simbolo + sufixo)
    for filho in no.filhos:
        imprimirArvore(filho, nivel + 1)
        
# Serializacao JSON
def arvore_para_dict(no: NoArvore) -> dict:

    return {
        "simbolo": no.simbolo,
        "terminal": no.eh_terminal,
        "filhos": [arvore_para_dict(f) for f in no.filhos],
    }


#Salva a arvore sintatica em formato JSON.
def salvarArvoreJSON(raiz: NoArvore, numero_linha: int) -> str:
    filename = f"arvore_linha_{numero_linha}.json"
    dados = {
        "linha": numero_linha,
        "arvore": arvore_para_dict(raiz),
    }
    with open(filename, "w", encoding="utf-8") as fh:
        json.dump(dados, fh, ensure_ascii=False, indent=2)
    print(f"Arvore JSON salva em: {filename}")
    return filename

def salvarArvoreMarkdown(raiz: NoArvore, numero_linha: int) -> None:
   
    def serializar(no: NoArvore, nivel: int) -> list[str]:
        sufixo = " (terminal)" if no.eh_terminal else ""
        linhas = ["  " * nivel + no.simbolo + sufixo]
        for filho in no.filhos:
            linhas.extend(serializar(filho, nivel + 1))
        return linhas

    arvore_txt = "\n".join(serializar(raiz, 0))

    with open("arvore_sintatica.md", "a", encoding="utf-8") as fh:
        fh.write(f"## Arvore Sintatica - Linha {numero_linha}\n\n")
        fh.write("```\n")
        fh.write(arvore_txt + "\n")
        fh.write("```\n\n")

    print(f"Arvore Markdown salva em: arvore_sintatica.md (linha {numero_linha})")
