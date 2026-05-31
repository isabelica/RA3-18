# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

# =-=-=-=-= Constantes globais =-=-=-=-= 

EPSILON: str = "vazio"      # representa ε nas produções
END_MARKER: str = "$"       # marcador de fim de entrada

# =-=-=-=-= Nó da árvore sintática =-=-=-=-=
class NoArvore:
    
    def __init__(self, simbolo: str, eh_terminal: bool = False) -> None:
        self.simbolo: str = simbolo
        self.eh_terminal: bool = eh_terminal
        self.filhos: list[NoArvore] = []

    def __repr__(self) -> str:
        tipo = "T" if self.eh_terminal else "NT"
        return f"No({self.simbolo!r}, {tipo}, filhos={len(self.filhos)})"

# =-=-=-=-= Resultado do parsing =-=-=-=-=
@dataclass
#Encapsula o resultado produzido por parsear().
class Derivacao:
    raiz: Optional[NoArvore] = None
    passos: list[str] = field(default_factory=list)
    sucesso: bool = False
    mensagem_erro: str = ""


# =-=-=-=-= Estrutura da gramática =-=-=-=-=
@dataclass
#Agrupa todas as informações da gramática LL(1).
class Gramatica:
    regras: dict[str, list[list[str]]] = field(default_factory=dict)
    nao_terminais: set[str] = field(default_factory=set)
    terminais: set[str] = field(default_factory=set)
    nullable: set[str] = field(default_factory=set)
    first: dict[str, set[str]] = field(default_factory=dict)
    follow: dict[str, set[str]] = field(default_factory=dict)
    tabela_ll1: dict[tuple[str, str], list[str]] = field(default_factory=dict)
    simbolo_inicial: str = "P"
