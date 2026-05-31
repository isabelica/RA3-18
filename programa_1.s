.section .text
.global _start

_start:
    @ Habilita VFP — double IEEE 754
    MRC P15, 0, R0, C1, C0, 2
    ORR R0, R0, #0xF00000
    MCR P15, 0, R0, C1, C0, 2
    MOV R0, #0x40000000
    FMXR FPEXC, R0

    @ =-=-=--=-=--= Linha 1 =-=-=--=-=--=
    LDR R0, =_k0_00000000
    VLDR d0, [R0]
    LDR R0, =_k1_00000000
    VLDR d1, [R0]
    VADD.F64 d2, d0, d1
    LDR R0, =_res_0
    VSTR d2, [R0]   @ resultado linha 1

    @ =-=-=--=-=--= Linha 2 =-=-=--=-=--=
    LDR R0, =_k2_00000000
    VLDR d0, [R0]
    LDR R0, =_k3_00000000
    VLDR d1, [R0]
    VSUB.F64 d2, d0, d1
    LDR R0, =_res_1
    VSTR d2, [R0]   @ resultado linha 2

    @ =-=-=--=-=--= Linha 3 =-=-=--=-=--=
    LDR R0, =_k4_00000000
    VLDR d0, [R0]
    LDR R0, =_k5_00000000
    VLDR d1, [R0]
    VMUL.F64 d2, d0, d1
    LDR R0, =_res_2
    VSTR d2, [R0]   @ resultado linha 3

    @ =-=-=--=-=--= Linha 4 =-=-=--=-=--=
    LDR R0, =_k6_00000000
    VLDR d0, [R0]
    LDR R0, =_k7_00000000
    VLDR d1, [R0]
    VDIV.F64 d2, d0, d1
    VCVT.S32.F64 S0, d2
    VCVT.F64.S32 d2, S0
    LDR R0, =_res_3
    VSTR d2, [R0]   @ resultado linha 4

    @ =-=-=--=-=--= Linha 5 =-=-=--=-=--=
    LDR R0, =_k8_00000000
    VLDR d0, [R0]
    LDR R0, =_k9_00000000
    VLDR d1, [R0]
    VDIV.F64 d3, d0, d1
    VCVT.S32.F64 S0, d3
    VCVT.F64.S32 d3, S0
    VMUL.F64 d3, d3, d1
    VSUB.F64 d2, d0, d3
    LDR R0, =_res_4
    VSTR d2, [R0]   @ resultado linha 5

    @ =-=-=--=-=--= Linha 6 =-=-=--=-=--=
    LDR R0, =_k10_00000000
    VLDR d0, [R0]
    LDR R0, =_k11_00000000
    VLDR d1, [R0]
    VCVT.S32.F64 S0, d1
    VMOV R2, S0          @ expoente em R2
    LDR R0, =_one_POW_13
    VLDR d2, [R0]    @ dest = 1.0
pow_loop_POW_13:
    CMP R2, #0
    BLE pow_end_POW_13
    VMUL.F64 d2, d2, d0
    SUB R2, R2, #1
    B pow_loop_POW_13
pow_end_POW_13:
    LDR R0, =_res_5
    VSTR d2, [R0]   @ resultado linha 6

    @ =-=-=--=-=--= Linha 7 =-=-=--=-=--=
    LDR R0, =_k13_00000000
    VLDR d0, [R0]
    LDR R0, =_k14_00000000
    VLDR d1, [R0]
    VDIV.F64 d2, d0, d1
    LDR R0, =_res_6
    VSTR d2, [R0]   @ resultado linha 7

    @ =-=-=--=-=--= Linha 8 =-=-=--=-=--=
    @ MEM store: A
    LDR R0, =_k15_00000000
    VLDR d0, [R0]
    LDR R0, =_var_A
    VSTR d0, [R0]
    LDR R0, =_res_7
    VSTR d0, [R0]   @ resultado linha 8

    @ =-=-=--=-=--= Linha 9 =-=-=--=-=--=
    @ MEM store: B
    LDR R0, =_k16_51EB851F
    VLDR d0, [R0]
    LDR R0, =_var_B
    VSTR d0, [R0]
    LDR R0, =_res_8
    VSTR d0, [R0]   @ resultado linha 9

    @ =-=-=--=-=--= Linha 10 =-=-=--=-=--=
    @ MEM load: A
    LDR R0, =_var_A
    VLDR d0, [R0]
    LDR R0, =_res_9
    VSTR d0, [R0]   @ resultado linha 10

    @ =-=-=--=-=--= Linha 11 =-=-=--=-=--=
    @ RES 1 → resultado da linha 10
    LDR R0, =_res_9
    VLDR d0, [R0]
    LDR R0, =_res_10
    VSTR d0, [R0]   @ resultado linha 11

    @ =-=-=--=-=--= Linha 12 =-=-=--=-=--=
    LDR R0, =_var_A
    VLDR d0, [R0]
    LDR R0, =_k17_00000000
    VLDR d1, [R0]
    VCMP.F64 d0, d1
    VMRS APSR_nzcv, FPSCR
    BGT _true_CMP_19
    LDR R0, =_zero_CMP_19
    VLDR d2, [R0]    @ falso
    B _end_CMP_19
_true_CMP_19:
    LDR R0, =_one_CMP_19
    VLDR d2, [R0]    @ verdadeiro
_end_CMP_19:
    LDR R0, =_res_11
    VSTR d2, [R0]   @ resultado linha 12

    @ =-=-=--=-=--= Linha 13 =-=-=--=-=--=
    LDR R0, =_var_B
    VLDR d0, [R0]
    LDR R0, =_k19_51EB851F
    VLDR d1, [R0]
    VCMP.F64 d0, d1
    VMRS APSR_nzcv, FPSCR
    BEQ _true_CMP_21
    LDR R0, =_zero_CMP_21
    VLDR d2, [R0]    @ falso
    B _end_CMP_21
_true_CMP_21:
    LDR R0, =_one_CMP_21
    VLDR d2, [R0]    @ verdadeiro
_end_CMP_21:
    LDR R0, =_res_12
    VSTR d2, [R0]   @ resultado linha 13

    @ =-=-=--=-=--= Linha 14 =-=-=--=-=--=
    LDR R0, =_var_A
    VLDR d1, [R0]
    LDR R0, =_k23_00000000
    VLDR d2, [R0]
    VCMP.F64 d1, d2
    VMRS APSR_nzcv, FPSCR
    BGT _true_CMP_25
    LDR R0, =_zero_CMP_25
    VLDR d3, [R0]    @ falso
    B _end_CMP_25
_true_CMP_25:
    LDR R0, =_one_CMP_25
    VLDR d3, [R0]    @ verdadeiro
_end_CMP_25:
    LDR R0, =_ifz_IFZ_26
    VLDR d2, [R0]
    VCMP.F64 d3, d2
    VMRS APSR_nzcv, FPSCR
    BEQ IF_ELSE_22    @ cond falsa → ELSE
    LDR R0, =_var_A
    VLDR d1, [R0]
    LDR R0, =_k26_00000000
    VLDR d2, [R0]
    VMUL.F64 d0, d1, d2
    B IF_END_23
IF_ELSE_22:
    LDR R0, =_k27_00000000
    VLDR d1, [R0]
    LDR R0, =_var_A
    VLDR d2, [R0]
    VADD.F64 d0, d1, d2
IF_END_23:
    LDR R0, =_res_13
    VSTR d0, [R0]   @ resultado linha 14

    @ =-=-=--=-=--= Linha 15 =-=-=--=-=--=
    LDR R0, =_var_B
    VLDR d1, [R0]
    LDR R0, =_k30_00000000
    VLDR d2, [R0]
    VCMP.F64 d1, d2
    VMRS APSR_nzcv, FPSCR
    BGT _true_CMP_32
    LDR R0, =_zero_CMP_32
    VLDR d3, [R0]    @ falso
    B _end_CMP_32
_true_CMP_32:
    LDR R0, =_one_CMP_32
    VLDR d3, [R0]    @ verdadeiro
_end_CMP_32:
    LDR R0, =_ifz_IFZ_33
    VLDR d2, [R0]
    VCMP.F64 d3, d2
    VMRS APSR_nzcv, FPSCR
    BEQ IF_ELSE_29    @ cond falsa → ELSE
    LDR R0, =_var_B
    VLDR d1, [R0]
    LDR R0, =_k33_00000000
    VLDR d2, [R0]
    VMUL.F64 d0, d1, d2
    B IF_END_30
IF_ELSE_29:
    LDR R0, =_var_B
    VLDR d1, [R0]
    LDR R0, =_k34_00000000
    VLDR d2, [R0]
    VDIV.F64 d0, d1, d2
IF_END_30:
    LDR R0, =_res_14
    VSTR d0, [R0]   @ resultado linha 15

    @ =-=-=--=-=--= Linha 16 =-=-=--=-=--=
FOR_START_36:
    LDR R0, =_var_A
    VLDR d1, [R0]
    LDR R0, =_k38_00000000
    VLDR d2, [R0]
    VCMP.F64 d1, d2
    VMRS APSR_nzcv, FPSCR
    BLT _true_CMP_40
    LDR R0, =_zero_CMP_40
    VLDR d3, [R0]    @ falso
    B _end_CMP_40
_true_CMP_40:
    LDR R0, =_one_CMP_40
    VLDR d3, [R0]    @ verdadeiro
_end_CMP_40:
    LDR R0, =_forz_FORZ_38
    VLDR d2, [R0]
    VCMP.F64 d3, d2
    VMRS APSR_nzcv, FPSCR
    BEQ FOR_END_37    @ sai
    @ MEM store: A
    LDR R0, =_var_A
    VLDR d1, [R0]
    LDR R0, =_k40_00000000
    VLDR d2, [R0]
    VADD.F64 d0, d1, d2
    LDR R0, =_var_A
    VSTR d0, [R0]
    B FOR_START_36
FOR_END_37:
    LDR R0, =_res_15
    VSTR d0, [R0]   @ resultado linha 16

    @ =-=-=--=-=--= Linha 17 =-=-=--=-=--=
    LDR R0, =_k41_00000000
    VLDR d1, [R0]
    LDR R0, =_k42_00000000
    VLDR d2, [R0]
    VADD.F64 d0, d1, d2
    LDR R0, =_k43_00000000
    VLDR d2, [R0]
    LDR R0, =_k44_00000000
    VLDR d3, [R0]
    VMUL.F64 d1, d2, d3
    VADD.F64 d2, d0, d1
    LDR R0, =_res_16
    VSTR d2, [R0]   @ resultado linha 17

    @ =-=-=--=-=--= Linha 18 =-=-=--=-=--=
    LDR R0, =_var_A
    VLDR d1, [R0]
    LDR R0, =_var_B
    VLDR d2, [R0]
    VADD.F64 d0, d1, d2
    LDR R0, =_k45_00000000
    VLDR d2, [R0]
    LDR R0, =_k46_00000000
    VLDR d3, [R0]
    VDIV.F64 d1, d2, d3
    VCVT.S32.F64 S0, d1
    VCVT.F64.S32 d1, S0
    VMUL.F64 d2, d0, d1
    LDR R0, =_res_17
    VSTR d2, [R0]   @ resultado linha 18

_end:
    B _end   @ halt

.section .data
.align 3   @ alinhamento 8 bytes para double
_res_0: .double 0.0  @ resultado linha 1
_k0_00000000: .word 0x00000000, 0x40240000  @ 10.0
_k1_00000000: .word 0x00000000, 0x40140000  @ 5.0
_res_1: .double 0.0  @ resultado linha 2
_k2_00000000: .word 0x00000000, 0x40348000  @ 20.5
_k3_00000000: .word 0x00000000, 0x40100000  @ 4.0
_res_2: .double 0.0  @ resultado linha 3
_k4_00000000: .word 0x00000000, 0x401C0000  @ 7.0
_k5_00000000: .word 0x00000000, 0x40080000  @ 3.0
_res_3: .double 0.0  @ resultado linha 4
_k6_00000000: .word 0x00000000, 0x402E0000  @ 15.0
_k7_00000000: .word 0x00000000, 0x40080000  @ 3.0
_res_4: .double 0.0  @ resultado linha 5
_k8_00000000: .word 0x00000000, 0x40360000  @ 22.0
_k9_00000000: .word 0x00000000, 0x401C0000  @ 7.0
_res_5: .double 0.0  @ resultado linha 6
_k10_00000000: .word 0x00000000, 0x40000000  @ 2.0
_k11_00000000: .word 0x00000000, 0x40200000  @ 8.0
_one_POW_13: .word 0x00000000, 0x3FF00000  @ 1.0
_res_6: .double 0.0  @ resultado linha 7
_k13_00000000: .word 0x00000000, 0x40590000  @ 100.0
_k14_00000000: .word 0x00000000, 0x40100000  @ 4.0
_res_7: .double 0.0  @ resultado linha 8
_var_A: .double 0.0  @ A
_k15_00000000: .word 0x00000000, 0x40490000  @ 50.0
_res_8: .double 0.0  @ resultado linha 9
_var_B: .double 0.0  @ B
_k16_51EB851F: .word 0x51EB851F, 0x40091EB8  @ 3.14
_res_9: .double 0.0  @ resultado linha 10
_res_10: .double 0.0  @ resultado linha 11
_res_11: .double 0.0  @ resultado linha 12
_k17_00000000: .word 0x00000000, 0x40240000  @ 10.0
_one_CMP_19: .word 0x00000000, 0x3FF00000  @ 1.0
_zero_CMP_19: .word 0x00000000, 0x00000000  @ 0.0
_res_12: .double 0.0  @ resultado linha 13
_k19_51EB851F: .word 0x51EB851F, 0x40091EB8  @ 3.14
_one_CMP_21: .word 0x00000000, 0x3FF00000  @ 1.0
_zero_CMP_21: .word 0x00000000, 0x00000000  @ 0.0
_res_13: .double 0.0  @ resultado linha 14
_k23_00000000: .word 0x00000000, 0x40240000  @ 10.0
_one_CMP_25: .word 0x00000000, 0x3FF00000  @ 1.0
_zero_CMP_25: .word 0x00000000, 0x00000000  @ 0.0
_ifz_IFZ_26: .word 0x00000000, 0x00000000  @ 0.0
_k26_00000000: .word 0x00000000, 0x40000000  @ 2.0
_k27_00000000: .word 0x00000000, 0x00000000  @ 0.0
_res_14: .double 0.0  @ resultado linha 15
_k30_00000000: .word 0x00000000, 0x3FF00000  @ 1.0
_one_CMP_32: .word 0x00000000, 0x3FF00000  @ 1.0
_zero_CMP_32: .word 0x00000000, 0x00000000  @ 0.0
_ifz_IFZ_33: .word 0x00000000, 0x00000000  @ 0.0
_k33_00000000: .word 0x00000000, 0x40000000  @ 2.0
_k34_00000000: .word 0x00000000, 0x3FE00000  @ 0.5
_res_15: .double 0.0  @ resultado linha 16
_forz_FORZ_38: .word 0x00000000, 0x00000000  @ 0.0
_k38_00000000: .word 0x00000000, 0x40590000  @ 100.0
_one_CMP_40: .word 0x00000000, 0x3FF00000  @ 1.0
_zero_CMP_40: .word 0x00000000, 0x00000000  @ 0.0
_k40_00000000: .word 0x00000000, 0x3FF00000  @ 1.0
_res_16: .double 0.0  @ resultado linha 17
_k41_00000000: .word 0x00000000, 0x40080000  @ 3.0
_k42_00000000: .word 0x00000000, 0x40100000  @ 4.0
_k43_00000000: .word 0x00000000, 0x40000000  @ 2.0
_k44_00000000: .word 0x00000000, 0x40140000  @ 5.0
_res_17: .double 0.0  @ resultado linha 18
_k45_00000000: .word 0x00000000, 0x40240000  @ 10.0
_k46_00000000: .word 0x00000000, 0x40000000  @ 2.0