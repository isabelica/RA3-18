# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from __future__ import annotations
import json
from modelos import NoArvore
from semantico import TabelaSimbolos, ErroSemantico


# =-=-=-=-= Árvore sintática =-=-=-=-=
def _no_para_dict(no: NoArvore) -> dict:
    return {
        "simbolo": no.simbolo,
        "terminal": no.eh_terminal,
        "tipo": getattr(no, "tipo", "?"),
        "filhos": [_no_para_dict(f) for f in no.filhos],
    }


def salvarArvoreJSON(raiz: NoArvore, numero_linha: int) -> str:
    filename = f"arvore_linha_{numero_linha}.json"
    dados = {"linha": numero_linha, "arvore": _no_para_dict(raiz)}
    with open(filename, "w", encoding="utf-8") as fh:
        json.dump(dados, fh, ensure_ascii=False, indent=2)
    print(f"  Árvore JSON salva: {filename}")
    return filename


def salvarArvoreMarkdown(raiz: NoArvore, numero_linha: int) -> None:
    def serializar(no: NoArvore, nivel: int) -> list:
        tipo = getattr(no, "tipo", "?")
        sufixo = f" : {tipo}" if tipo not in ("?", "op", "epsilon") else ""
        if no.eh_terminal:
            sufixo += " (terminal)"
        linhas = ["  " * nivel + no.simbolo + sufixo]
        for filho in no.filhos:
            linhas.extend(serializar(filho, nivel + 1))
        return linhas

    txt = "\n".join(serializar(raiz, 0))
    with open("arvore_sintatica.md", "a", encoding="utf-8") as fh:
        fh.write(f"## Árvore Sintática Atribuída — Linha {numero_linha}\n\n")
        fh.write("```\n" + txt + "\n```\n\n")
    print(f"  Árvore MD salva: arvore_sintatica.md (linha {numero_linha})")


# =-=-=-=-= Tabela de símbolos =-=-=-=-=

def salvarTabelaSimbolos(tabela: TabelaSimbolos) -> None:
    with open("tabela_simbolos.md", "w", encoding="utf-8") as fh:
        fh.write("# Tabela de Símbolos\n\n")
        fh.write("## Variáveis Declaradas\n\n")
        simbolos = tabela.todos_simbolos()
        if not simbolos:
            fh.write("Nenhuma variável declarada.\n\n")
        else:
            fh.write("| Nome | Tipo | Linha Declaração | Linhas de Uso |\n")
            fh.write("|------|------|:----------------:|---------------|\n")
            for s in simbolos:
                usos = ", ".join(str(l) for l in s.linhas_uso) or "—"
                fh.write(f"| `{s.nome}` | `{s.tipo}` | {s.linha_def} | {usos} |\n")
        fh.write("\n## Regras de Escopo\n\n")
        fh.write("- Cada arquivo representa um escopo independente.\n")
        fh.write("- Variáveis declaradas com `(V MEM)` são visíveis em todo o programa.\n")
        fh.write("- Tipos são estáticos e fortes: uma vez declarado, o tipo não muda.\n")
        fh.write("- Uso de variável não declarada é erro semântico.\n")
        fh.write("- `RES` é keyword reservada (não pode ser nome de variável).\n")
    print("  Tabela de símbolos salva: tabela_simbolos.md")


# =-=-=-=-= Erros semânticos =-=-=-=-=

def salvarErrosSemanticos(todos_erros: list) -> None:
    """todos_erros: list[ErroSemantico]"""
    with open("erros_semanticos.md", "w", encoding="utf-8") as fh:
        fh.write("# Relatório de Erros Semânticos\n\n")
        if not todos_erros:
            fh.write("Nenhum erro semântico encontrado.\n")
        else:
            fh.write(f"Total de erros: **{len(todos_erros)}**\n\n")
            fh.write("| Linha | Mensagem |\n|:-----:|---------|\n")
            for e in todos_erros:
                fh.write(f"| {e.linha} | {e.mensagem} |\n")
    print("  Erros semânticos salvos: erros_semanticos.md")


# =-=-=-=-= Regras de tipos (cálculo de sequentes) =-=-=-=-=

def salvarJulgamentoTipos() -> None:
    with open("julgamento_tipos.md", "w", encoding="utf-8") as fh:
        fh.write("# Sistema de Tipos — Cálculo de Sequentes\n\n")
        fh.write("## Tipos Suportados\n\n")
        fh.write("```\nT ::= int | real | bool\n```\n\n")
        fh.write("## Regras de Literais\n\n")
        fh.write("```\n")
        fh.write("          n ∈ ℤ\n")
        fh.write("  ─────────────────  (INT-LIT)\n")
        fh.write("   Γ ⊢ n : int\n\n")
        fh.write("          r ∈ ℝ \\ ℤ\n")
        fh.write("  ─────────────────  (REAL-LIT)\n")
        fh.write("   Γ ⊢ r : real\n")
        fh.write("```\n\n")
        fh.write("## Regras Aritméticas\n\n")
        fh.write("```\n")
        fh.write("  Γ ⊢ e₁ : int    Γ ⊢ e₂ : int\n")
        fh.write("  ─────────────────────────────  (ARITH-INT)  op ∈ {+, -, *}\n")
        fh.write("      Γ ⊢ (e₁ e₂ op) : int\n\n")
        fh.write("  Γ ⊢ e₁ : T₁    Γ ⊢ e₂ : T₂    T₁,T₂ ∈ {int,real}\n")
        fh.write("  ────────────────────────────────────────────  (ARITH-REAL)  op ∈ {+, -, *}\n")
        fh.write("      Γ ⊢ (e₁ e₂ op) : promover(T₁,T₂)\n\n")
        fh.write("  Γ ⊢ e₁ : int    Γ ⊢ e₂ : int\n")
        fh.write("  ─────────────────────────────  (DIV-INT)  op ∈ {/, %}\n")
        fh.write("      Γ ⊢ (e₁ e₂ op) : int\n\n")
        fh.write("  Γ ⊢ e₁ : T₁    Γ ⊢ e₂ : T₂    T₁,T₂ ∈ {int,real}\n")
        fh.write("  ──────────────────────────────────────────  (DIV-REAL)\n")
        fh.write("      Γ ⊢ (e₁ e₂ |) : real\n\n")
        fh.write("  Γ ⊢ e₁ : T    T ∈ {int,real}    Γ ⊢ e₂ : int\n")
        fh.write("  ───────────────────────────────────────────  (POW)\n")
        fh.write("      Γ ⊢ (e₁ e₂ ^) : T\n")
        fh.write("```\n\n")
        fh.write("## Regras Relacionais\n\n")
        fh.write("```\n")
        fh.write("  Γ ⊢ e₁ : T    Γ ⊢ e₂ : T    T ∈ {int,real}\n")
        fh.write("  op ∈ {>, <, >=, <=, ==, !=}\n")
        fh.write("  ──────────────────────────────────────────  (REL)\n")
        fh.write("      Γ ⊢ (e₁ e₂ op) : bool\n")
        fh.write("```\n\n")
        fh.write("## Regras de Memória\n\n")
        fh.write("```\n")
        fh.write("  Γ ⊢ e : T    T ∈ {int, real}\n")
        fh.write("  ──────────────────────────────  (MEM-STORE)\n")
        fh.write("  Γ[x ↦ T] ⊢ (e x MEM) : T\n\n")
        fh.write("  x ∈ dom(Γ)    Γ(x) = T\n")
        fh.write("  ────────────────────────  (MEM-LOAD)\n")
        fh.write("       Γ ⊢ (x) : T\n\n")
        fh.write("  Γ ⊢ n : int    resultado(i - n) = T\n")
        fh.write("  ───────────────────────────────────  (RES)\n")
        fh.write("       Γ ⊢ (n RES) : T\n")
        fh.write("```\n\n")
        fh.write("## Regras de Controle\n\n")
        fh.write("```\n")
        fh.write("  Γ ⊢ cond : bool    Γ ⊢ e₁ : T    Γ ⊢ e₂ : T\n")
        fh.write("  ─────────────────────────────────────────────  (IF)\n")
        fh.write("       Γ ⊢ (cond e₁ e₂ IF) : T\n\n")
        fh.write("  Γ ⊢ cond : bool    Γ ⊢ corpo : T\n")
        fh.write("  ──────────────────────────────────  (FOR)\n")
        fh.write("      Γ ⊢ (cond corpo FOR) : T\n")
        fh.write("```\n\n")
        fh.write("## Função de Promoção\n\n")
        fh.write("```\npromover(T₁, T₂) = real  se T₁ = real ∨ T₂ = real\n")
        fh.write("                   int   se T₁ = int  ∧ T₂ = int\n```\n")
    print("  Regras de tipos salvas: julgamento_tipos.md")
