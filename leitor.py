# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

import os
import re

# =-=-=-=-= Tipos de token (compatíveis com a Fase 1) =-=-=-=-=
TOKEN_LPAREN     = "LPAREN"
TOKEN_RPAREN     = "RPAREN"
TOKEN_NUMBER     = "NUMBER"
TOKEN_OPERATOR   = "OPERATOR"
TOKEN_KEYWORD    = "KEYWORD"      # RES, IF, FOR
TOKEN_IDENTIFIER = "IDENTIFIER"   # nomes de memória: letras maiúsculas
TOKEN_START      = "START"
TOKEN_END        = "END"
TOKEN_COMMENT    = "COMMENT"      # descartado antes do parser

_OPERADORES = frozenset({
    '+', '-', '*', '/', '|', '%', '^',
    '>', '<', '>=', '<=', '==', '!=',
})
_KEYWORDS_MAP = {'RES': TOKEN_KEYWORD, 'IF': TOKEN_KEYWORD,
                 'FOR': TOKEN_KEYWORD, 'START': TOKEN_START, 'END': TOKEN_END}


class LexerError(Exception):
    pass


class Token:
    def __init__(self, tipo: str, valor: str, linha: int = 0):
        self.tipo  = tipo
        self.valor = valor
        self.linha = linha   # número da linha no arquivo fonte

    def __repr__(self):
        return f"Token({self.tipo}, {self.valor!r}, L{self.linha})"

    def __eq__(self, other):
        return (isinstance(other, Token)
                and self.tipo == other.tipo
                and self.valor == other.valor)


# =-=-=-=-= Remoção de comentários *{ ... }* =-=-=-=-=

def _remover_comentarios(texto: str) -> str:
    """Remove comentários *{ ... }* preservando newlines para manter numeração."""
    resultado = []
    i = 0
    n = len(texto)
    dentro = False
    while i < n:
        if not dentro and i + 1 < n and texto[i] == '*' and texto[i+1] == '{':
            dentro = True
            i += 2
        elif dentro and i + 1 < n and texto[i] == '}' and texto[i+1] == '*':
            dentro = False
            i += 2
        elif dentro:
            if texto[i] == '\n':
                resultado.append('\n')  # preserva para contar linhas
            i += 1
        else:
            resultado.append(texto[i])
            i += 1
    return ''.join(resultado)


# =-=-=-=-= AFD: tokenizar uma linha (baseado na Fase 1) =-=-=-=-=

def _tokenizar_linha(linha: str, numero_linha: int) -> list:
    # Tokeniza uma linha usando AFD com estados-função (Fase 1 adaptada)
    tokens = []
    pos = 0
    while pos < len(linha):
        c = linha[pos]
        if c in ' \t\r':
            pos += 1
        elif c == '(':
            tokens.append(Token(TOKEN_LPAREN, '(', numero_linha))
            pos += 1
        elif c == ')':
            tokens.append(Token(TOKEN_RPAREN, ')', numero_linha))
            pos += 1
        elif c.isdigit():
            tok, pos = _estado_numero(linha, pos, numero_linha)
            tokens.append(tok)
        elif c == '.':
            raise LexerError(
                f"Linha {numero_linha}: número malformado — ponto sem dígito antes na posição {pos}")
        elif c == '-':
            if _espera_operando(tokens):
                if pos + 1 < len(linha) and (linha[pos+1].isdigit() or linha[pos+1] == '.'):
                    tok, pos = _estado_numero_negativo(linha, pos, numero_linha)
                    tokens.append(tok)
                else:
                    tokens.append(Token(TOKEN_OPERATOR, '-', numero_linha))
                    pos += 1
            else:
                tokens.append(Token(TOKEN_OPERATOR, '-', numero_linha))
                pos += 1
        elif c in '+*%^':
            tokens.append(Token(TOKEN_OPERATOR, c, numero_linha))
            pos += 1
        elif c == '|':
            tokens.append(Token(TOKEN_OPERATOR, '|', numero_linha))
            pos += 1
        elif c == '/':
            tokens.append(Token(TOKEN_OPERATOR, '/', numero_linha))
            pos += 1
        elif c == '>':
            if pos + 1 < len(linha) and linha[pos+1] == '=':
                tokens.append(Token(TOKEN_OPERATOR, '>=', numero_linha))
                pos += 2
            else:
                tokens.append(Token(TOKEN_OPERATOR, '>', numero_linha))
                pos += 1
        elif c == '<':
            if pos + 1 < len(linha) and linha[pos+1] == '=':
                tokens.append(Token(TOKEN_OPERATOR, '<=', numero_linha))
                pos += 2
            else:
                tokens.append(Token(TOKEN_OPERATOR, '<', numero_linha))
                pos += 1
        elif c == '=':
            if pos + 1 < len(linha) and linha[pos+1] == '=':
                tokens.append(Token(TOKEN_OPERATOR, '==', numero_linha))
                pos += 2
            else:
                raise LexerError(
                    f"Linha {numero_linha}: operador '=' inválido na posição {pos} (use '==')")
        elif c == '!':
            if pos + 1 < len(linha) and linha[pos+1] == '=':
                tokens.append(Token(TOKEN_OPERATOR, '!=', numero_linha))
                pos += 2
            else:
                raise LexerError(
                    f"Linha {numero_linha}: operador '!' inválido na posição {pos} (use '!=')")
        elif c.isalpha():
            tok, pos = _estado_palavra(linha, pos, numero_linha)
            tokens.append(tok)
        else:
            raise LexerError(
                f"Linha {numero_linha}: caractere inválido '{c}' na posição {pos}")
    return tokens


def _espera_operando(tokens: list) -> bool:
    if not tokens:
        return True
    return tokens[-1].tipo in (TOKEN_LPAREN, TOKEN_OPERATOR)


def _estado_numero(linha: str, pos: int, nl: int):
    num = ""
    while pos < len(linha) and linha[pos].isdigit():
        num += linha[pos]; pos += 1
    if pos < len(linha) and linha[pos] == '.':
        num += '.'; pos += 1
        if pos >= len(linha) or not linha[pos].isdigit():
            raise LexerError(f"Linha {nl}: ponto sem decimais na posição {pos}")
        while pos < len(linha) and linha[pos].isdigit():
            num += linha[pos]; pos += 1
        if pos < len(linha) and linha[pos] == '.':
            raise LexerError(f"Linha {nl}: segundo ponto na posição {pos}")
    return Token(TOKEN_NUMBER, num, nl), pos


def _estado_numero_negativo(linha: str, pos: int, nl: int):
    num = "-"; pos += 1
    while pos < len(linha) and linha[pos].isdigit():
        num += linha[pos]; pos += 1
    if pos < len(linha) and linha[pos] == '.':
        num += '.'; pos += 1
        if pos >= len(linha) or not linha[pos].isdigit():
            raise LexerError(f"Linha {nl}: ponto sem decimais na posição {pos}")
        while pos < len(linha) and linha[pos].isdigit():
            num += linha[pos]; pos += 1
    return Token(TOKEN_NUMBER, num, nl), pos


def _estado_palavra(linha: str, pos: int, nl: int):
    palavra = ""
    while pos < len(linha) and linha[pos].isalpha():
        palavra += linha[pos]; pos += 1
    if palavra in _KEYWORDS_MAP:
        return Token(_KEYWORDS_MAP[palavra], palavra, nl), pos
    if palavra.isupper():
        return Token(TOKEN_IDENTIFIER, palavra, nl), pos
    raise LexerError(
        f"Linha {nl}: identificador inválido '{palavra}' (deve ser maiúsculo)")


# =-=-=-=-= Função principal: ler arquivo completo =-=-=-=-=

def lerArquivo(arquivo: str) -> tuple:
    
    if not os.path.isfile(arquivo):
        raise FileNotFoundError(f"Arquivo não encontrado: {arquivo}")

    with open(arquivo, 'r', encoding='utf-8') as fh:
        texto_bruto = fh.read()

    # Remove comentários *{ ... }*
    texto = _remover_comentarios(texto_bruto)

    linhas_brutas = texto.split('\n')
    erros = []
    linhas_tokens = []   # list[list[Token]]
    tem_start = False
    tem_end   = False
    dentro_programa = False
    num_linha_real  = 0

    for linha in linhas_brutas:
        num_linha_real += 1
        linha_strip = linha.strip()
        if not linha_strip:
            continue

        try:
            toks = _tokenizar_linha(linha_strip, num_linha_real)
        except LexerError as e:
            erros.append(str(e))
            continue

        if not toks:
            continue

        # Detecta START — aceita: (START), ( START ), START
        tipos = [t.tipo for t in toks]
        valores = [t.valor for t in toks]
        eh_start = (
            (len(toks) == 1 and toks[0].tipo == TOKEN_START) or
            (len(toks) == 3 and toks[0].tipo == TOKEN_LPAREN
             and toks[1].tipo == TOKEN_START and toks[2].tipo == TOKEN_RPAREN)
        )
        eh_end = (
            (len(toks) == 1 and toks[0].tipo == TOKEN_END) or
            (len(toks) == 3 and toks[0].tipo == TOKEN_LPAREN
             and toks[1].tipo == TOKEN_END and toks[2].tipo == TOKEN_RPAREN)
        )
        if eh_start:
            if tem_start:
                erros.append(f"Linha {num_linha_real}: START duplicado")
            tem_start = True
            dentro_programa = True
            continue
        if eh_end:
            tem_end = True
            dentro_programa = False
            continue

        if dentro_programa:
            linhas_tokens.append(toks)

    # Validações de estrutura
    if not tem_start:
        erros.append("Programa sem linha START")
    if not tem_end:
        erros.append("Programa sem linha END")

    return linhas_tokens, erros


def tokens_para_strings(linhas_tokens: list) -> list:
    # Converte list[list[Token]] → list[list[str]] para o parser LL(1).
    return [[tok.valor for tok in linha] for linha in linhas_tokens]
