# Isabella Barbosa de Brito - isabelica
#
# Nome do grupo no Canvas: RA2 18

from __future__ import annotations
import struct
from modelos import NoArvore


# =-=-=-=-= Conversão IEEE 754 =-=-=-=-=

def _double_to_words(val: float) -> tuple:
    """Converte double em duas palavras de 32 bits (little-endian)."""
    b = struct.pack('<d', val)
    lo = struct.unpack('<I', b[0:4])[0]
    hi = struct.unpack('<I', b[4:8])[0]
    return lo, hi


def _eh_numero(s: str) -> bool:
    try:
        float(s); return True
    except (ValueError, TypeError):
        return False


def _eh_variavel(s: str) -> bool:
    return bool(s) and s[0].isupper() and s not in {"IF", "FOR", "RES"}


# =-=-=-=-= Contexto do gerador =-=-=-=-=

class _Ctx:
    def __init__(self):
        self.label_count  = 0
        self.variaveis    = set()
        self.data         = []          # linhas da .data
        self.data_labels  = {}
        self.codigo       = []          # linhas da .text
        self.num_resultados = 0
        self._dreg_sp     = 0

    # Labels
    def label(self, prefixo="L") -> str:
        self.label_count += 1
        return f"{prefixo}_{self.label_count}"

    # Pilha de registradores VFP
    def alloc(self) -> str:
        r = self._dreg_sp
        if r > 15:
            raise RuntimeError("VFP regs esgotados (max d15)")
        self._dreg_sp += 1
        return f"d{r}"

    def free(self): 
        if self._dreg_sp > 0:
            self._dreg_sp -= 1

    def reset(self):
        self._dreg_sp = 0

    # Emissão
    def emit(self, s):        self.codigo.append(s)
    def lbl(self, s):         self.codigo.append(f"{s}:")
    def i(self, s):           self.codigo.append(f"    {s}")
    def c(self, s):           self.codigo.append(f"    @ {s}")

    # Seção .data
    def const_double(self, dreg: str, val_str: str):
        # Carrega double em dreg via pool de literais — sem truncamento.
        val = float(val_str)
        lo, hi = _double_to_words(val)
        lbl = f"_k{self.label_count}_{lo:08X}"
        self.label_count += 1
        self.data.append(f"{lbl}: .word 0x{lo:08X}, 0x{hi:08X}  @ {val}")
        self.i(f"LDR R0, ={lbl}")
        self.i(f"VLDR {dreg}, [R0]")

    def ensure_var(self, nome: str):
        if nome not in self.variaveis:
            self.variaveis.add(nome)
            self.data.append(f"_var_{nome}: .double 0.0  @ {nome}")

    def ensure_result(self, idx: int):
        lbl = f"_res_{idx}"
        if lbl not in self.data_labels:
            self.data_labels[lbl] = True
            self.data.append(f"{lbl}: .double 0.0  @ resultado linha {idx+1}")


# =-=-=-=-= Extração de elementos =-=-=-=-=

def _elementos(no_p: NoArvore) -> list:
    # Coleta elementos diretos de P como (tipo, valor)
    result = []

    def vis(no: NoArvore, prof: int):
        if no.simbolo == "P" and prof > 0:
            result.append(("no", no)); return
        if no.eh_terminal:
            s = no.simbolo
            if s in ("(", ")"): return
            if _eh_numero(s):   result.append(("num", s))
            elif s in ('+','-','*','/','|','%','^',
                       '>','<','>=','<=','==','!='): result.append(("op", s))
            elif s in ("IF","FOR","RES"):            result.append(("kw", s))
            elif _eh_variavel(s):                   result.append(("var", s))
            return
        for f in no.filhos: vis(f, prof+1)

    for f in no_p.filhos: vis(f, 1)
    return result


# =-=-=-=-= Núcleo da geração =-=-=-=-=

def _gerar_p(no: NoArvore, ctx: _Ctx, dest=None) -> str:
    # Gera código para nó P. Resultado double em dreg retornado.
    elems = _elementos(no)
    if not elems:
        d = dest or ctx.alloc()
        ctx.const_double(d, "0.0"); return d

    ultimo = elems[-1]

    if ultimo == ("kw", "IF"):
        return _if(no, elems, ctx, dest)
    if ultimo == ("kw", "FOR"):
        return _for(no, elems, ctx, dest)
    if ultimo == ("kw", "RES"):
        return _res(elems, ctx, dest)
    if len(elems)==2 and elems[1][0]=="var":
        return _store(elems[0], elems[1][1], ctx, dest)
    if len(elems)==1 and elems[0][0]=="var":
        return _load(elems[0][1], ctx, dest)

    return _rpn(elems, ctx, dest)


def _operando(elem: tuple, ctx: _Ctx) -> str:
    # Avalia um elemento e retorna dreg com resultado.
    tipo, val = elem
    d = ctx.alloc()
    if tipo == "num":
        ctx.const_double(d, val)
    elif tipo == "var":
        ctx.ensure_var(val)
        ctx.i(f"LDR R0, =_var_{val}")
        ctx.i(f"VLDR {d}, [R0]")
    elif tipo == "no":
        _gerar_p(val, ctx, dest=d)
    else:
        ctx.const_double(d, "0.0")
    return d


def _rpn(elems: list, ctx: _Ctx, dest=None) -> str:
    # Avalia expressão RPN.
    if len(elems) == 1:
        d = dest or ctx.alloc()
        tipo, val = elems[0]
        if tipo == "num":   ctx.const_double(d, val)
        elif tipo == "var": ctx.ensure_var(val); ctx.i(f"LDR R0, =_var_{val}"); ctx.i(f"VLDR {d}, [R0]")
        elif tipo == "no":  _gerar_p(val, ctx, dest=d)
        else:               ctx.const_double(d, "0.0")
        return d

    if elems[-1][0] == "op":
        op = elems[-1][1]
        da = _operando(elems[0], ctx)
        db = _operando(elems[1], ctx)
        dd = dest or ctx.alloc()
        _op(op, dd, da, db, ctx)
        ctx.free(); ctx.free()
        return dd

    # Fallback: último operando
    return _operando(elems[-1], ctx)


def _op(op: str, dest: str, a: str, b: str, ctx: _Ctx):
    # Emite instruções VFP para o operador.
    if op == '+':
        ctx.i(f"VADD.F64 {dest}, {a}, {b}")
    elif op == '-':
        ctx.i(f"VSUB.F64 {dest}, {a}, {b}")
    elif op == '*':
        ctx.i(f"VMUL.F64 {dest}, {a}, {b}")
    elif op == '/':
        # Divisão inteira: trunc(a/b)
        ctx.i(f"VDIV.F64 {dest}, {a}, {b}")
        ctx.i(f"VCVT.S32.F64 S0, {dest}")
        ctx.i(f"VCVT.F64.S32 {dest}, S0")
    elif op == '|':
        # Divisão real
        ctx.i(f"VDIV.F64 {dest}, {a}, {b}")
    elif op == '%':
        # Resto: a - trunc(a/b)*b
        tmp = ctx.alloc()
        ctx.i(f"VDIV.F64 {tmp}, {a}, {b}")
        ctx.i(f"VCVT.S32.F64 S0, {tmp}")
        ctx.i(f"VCVT.F64.S32 {tmp}, S0")
        ctx.i(f"VMUL.F64 {tmp}, {tmp}, {b}")
        ctx.i(f"VSUB.F64 {dest}, {a}, {tmp}")
        ctx.free()
    elif op == '^':
        lbl = ctx.label("POW")
        one_lo, one_hi = _double_to_words(1.0)
        olbl = f"_one_{lbl}"
        ctx.data.append(f"{olbl}: .word 0x{one_lo:08X}, 0x{one_hi:08X}  @ 1.0")
        ctx.i(f"VCVT.S32.F64 S0, {b}")
        ctx.i(f"VMOV R2, S0          @ expoente em R2")
        ctx.i(f"LDR R0, ={olbl}")
        ctx.i(f"VLDR {dest}, [R0]    @ dest = 1.0")
        ctx.lbl(f"pow_loop_{lbl}")
        ctx.i(f"CMP R2, #0")
        ctx.i(f"BLE pow_end_{lbl}")
        ctx.i(f"VMUL.F64 {dest}, {dest}, {a}")
        ctx.i(f"SUB R2, R2, #1")
        ctx.i(f"B pow_loop_{lbl}")
        ctx.lbl(f"pow_end_{lbl}")
    elif op in ('>', '<', '>=', '<=', '==', '!='):
        _relacional(op, dest, a, b, ctx)
    else:
        ctx.c(f"operador não implementado: {op}")


def _relacional(op: str, dest: str, a: str, b: str, ctx: _Ctx):
    # Comparação VFP: dest = 1.0 se verdadeiro, 0.0 se falso.
    lbl = ctx.label("CMP")
    branch = {'>':'BGT','<':'BLT','>=':'BGE','<=':'BLE','==':'BEQ','!=':'BNE'}[op]
    olo, ohi = _double_to_words(1.0)
    zlo, zhi = _double_to_words(0.0)
    ctx.data.append(f"_one_{lbl}: .word 0x{olo:08X}, 0x{ohi:08X}  @ 1.0")
    ctx.data.append(f"_zero_{lbl}: .word 0x{zlo:08X}, 0x{zhi:08X}  @ 0.0")
    ctx.i(f"VCMP.F64 {a}, {b}")
    ctx.i(f"VMRS APSR_nzcv, FPSCR")
    ctx.i(f"{branch} _true_{lbl}")
    ctx.i(f"LDR R0, =_zero_{lbl}")
    ctx.i(f"VLDR {dest}, [R0]    @ falso")
    ctx.i(f"B _end_{lbl}")
    ctx.lbl(f"_true_{lbl}")
    ctx.i(f"LDR R0, =_one_{lbl}")
    ctx.i(f"VLDR {dest}, [R0]    @ verdadeiro")
    ctx.lbl(f"_end_{lbl}")


# =-=-=-=-= Comandos especiais =-=-=-=-=

def _store(elem0: tuple, nome: str, ctx: _Ctx, dest=None) -> str:
    ctx.ensure_var(nome)
    ctx.c(f"MEM store: {nome}")
    d = dest or ctx.alloc()
    tipo, val = elem0
    if tipo == "num":   ctx.const_double(d, val)
    elif tipo == "var": ctx.ensure_var(val); ctx.i(f"LDR R0, =_var_{val}"); ctx.i(f"VLDR {d}, [R0]")
    elif tipo == "no":  _gerar_p(val, ctx, dest=d)
    else:               ctx.const_double(d, "0.0")
    ctx.i(f"LDR R0, =_var_{nome}")
    ctx.i(f"VSTR {d}, [R0]")
    return d


def _load(nome: str, ctx: _Ctx, dest=None) -> str:
    ctx.ensure_var(nome)
    ctx.c(f"MEM load: {nome}")
    d = dest or ctx.alloc()
    ctx.i(f"LDR R0, =_var_{nome}")
    ctx.i(f"VLDR {d}, [R0]")
    return d


def _res(elems: list, ctx: _Ctx, dest=None) -> str:
    d = dest or ctx.alloc()
    try:
        n = int(float(elems[0][1])) if elems else 0
    except (ValueError, TypeError):
        n = 0
    idx = max(0, ctx.num_resultados - n)
    ctx.c(f"RES {n} → resultado da linha {idx+1}")
    ctx.ensure_result(idx)
    ctx.i(f"LDR R0, =_res_{idx}")
    ctx.i(f"VLDR {d}, [R0]")
    return d


def _if(no_p: NoArvore, elems: list, ctx: _Ctx, dest=None) -> str:
    sub = [v for t, v in elems if t == "no"]
    lbl_else = ctx.label("IF_ELSE")
    lbl_fim  = ctx.label("IF_END")
    d = dest or ctx.alloc()

    # Avalia condição
    dc = _gerar_p(sub[0], ctx) if sub else ctx.alloc()
    if not sub: ctx.const_double(dc, "0.0")

    # Compara com 0.0
    lz = ctx.label("IFZ")
    zlo, zhi = _double_to_words(0.0)
    ctx.data.append(f"_ifz_{lz}: .word 0x{zlo:08X}, 0x{zhi:08X}  @ 0.0")
    dz = ctx.alloc()
    ctx.i(f"LDR R0, =_ifz_{lz}")
    ctx.i(f"VLDR {dz}, [R0]")
    ctx.i(f"VCMP.F64 {dc}, {dz}")
    ctx.i(f"VMRS APSR_nzcv, FPSCR")
    ctx.i(f"BEQ {lbl_else}    @ cond falsa → ELSE")
    ctx.free(); ctx.free()

    # Ramo THEN
    if len(sub) >= 2: _gerar_p(sub[1], ctx, dest=d)
    else: ctx.const_double(d, "0.0")
    ctx.i(f"B {lbl_fim}")

    # Ramo ELSE
    ctx.lbl(lbl_else)
    if len(sub) >= 3: _gerar_p(sub[2], ctx, dest=d)
    else: ctx.const_double(d, "0.0")

    ctx.lbl(lbl_fim)
    return d


def _for(no_p: NoArvore, elems: list, ctx: _Ctx, dest=None) -> str:
    sub = [v for t, v in elems if t == "no"]
    lbl_ini = ctx.label("FOR_START")
    lbl_fim = ctx.label("FOR_END")
    d = dest or ctx.alloc()

    lz = ctx.label("FORZ")
    zlo, zhi = _double_to_words(0.0)
    ctx.data.append(f"_forz_{lz}: .word 0x{zlo:08X}, 0x{zhi:08X}  @ 0.0")

    ctx.lbl(lbl_ini)
    dc = _gerar_p(sub[0], ctx) if sub else ctx.alloc()
    if not sub: ctx.const_double(dc, "0.0")
    dz = ctx.alloc()
    ctx.i(f"LDR R0, =_forz_{lz}")
    ctx.i(f"VLDR {dz}, [R0]")
    ctx.i(f"VCMP.F64 {dc}, {dz}")
    ctx.i(f"VMRS APSR_nzcv, FPSCR")
    ctx.i(f"BEQ {lbl_fim}    @ sai")
    ctx.free(); ctx.free()

    if len(sub) >= 2: _gerar_p(sub[1], ctx, dest=d)
    else: ctx.const_double(d, "0.0")
    ctx.i(f"B {lbl_ini}")
    ctx.lbl(lbl_fim)
    return d


# =-=-=-=-= API pública =-=-=-=-=

def gerarAssembly(arvores: list, numero_arquivo: int) -> str:
    # Gera Assembly ARMv7 completo. Só chamado para programas sem erros semânticos
    ctx = _Ctx()

    ctx.emit(".section .text")
    ctx.emit(".global _start")
    ctx.emit("")
    ctx.emit("_start:")
    ctx.c("Habilita VFP — double IEEE 754")
    ctx.i("MRC P15, 0, R0, C1, C0, 2")
    ctx.i("ORR R0, R0, #0xF00000")
    ctx.i("MCR P15, 0, R0, C1, C0, 2")
    ctx.i("MOV R0, #0x40000000")
    ctx.i("FMXR FPEXC, R0")
    ctx.emit("")

    for arvore, numero_linha in arvores:
        ctx.c(f"=-=-=--=-=--= Linha {numero_linha} =-=-=--=-=--=")
        ctx.reset()
        ctx.ensure_result(ctx.num_resultados)

        dreg = _gerar_p(arvore, ctx)

        ctx.i(f"LDR R0, =_res_{ctx.num_resultados}")
        ctx.i(f"VSTR {dreg}, [R0]   @ resultado linha {numero_linha}")
        ctx.num_resultados += 1
        ctx.emit("")

    ctx.emit("_end:")
    ctx.i("B _end   @ halt")
    ctx.emit("")
    ctx.emit(".section .data")
    ctx.emit(".align 3   @ alinhamento 8 bytes para double")
    for linha in ctx.data:
        ctx.emit(linha)

    return "\n".join(ctx.codigo)


def salvarAssembly(codigo: str, numero_arquivo: int) -> str:
    filename = f"programa_{numero_arquivo}.s"
    with open(filename, "w", encoding="utf-8") as fh:
        fh.write(codigo)
    print(f"Assembly salvo em: {filename}")
    return filename
