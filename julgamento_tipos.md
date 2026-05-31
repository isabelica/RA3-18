# Sistema de Tipos — Cálculo de Sequentes

## Tipos Suportados

```
T ::= int | real | bool
```

## Regras de Literais

```
          n ∈ ℤ
  ─────────────────  (INT-LIT)
   Γ ⊢ n : int

          r ∈ ℝ \ ℤ
  ─────────────────  (REAL-LIT)
   Γ ⊢ r : real
```

## Regras Aritméticas

```
  Γ ⊢ e₁ : int    Γ ⊢ e₂ : int
  ─────────────────────────────  (ARITH-INT)  op ∈ {+, -, *}
      Γ ⊢ (e₁ e₂ op) : int

  Γ ⊢ e₁ : T₁    Γ ⊢ e₂ : T₂    T₁,T₂ ∈ {int,real}
  ────────────────────────────────────────────  (ARITH-REAL)  op ∈ {+, -, *}
      Γ ⊢ (e₁ e₂ op) : promover(T₁,T₂)

  Γ ⊢ e₁ : int    Γ ⊢ e₂ : int
  ─────────────────────────────  (DIV-INT)  op ∈ {/, %}
      Γ ⊢ (e₁ e₂ op) : int

  Γ ⊢ e₁ : T₁    Γ ⊢ e₂ : T₂    T₁,T₂ ∈ {int,real}
  ──────────────────────────────────────────  (DIV-REAL)
      Γ ⊢ (e₁ e₂ |) : real

  Γ ⊢ e₁ : T    T ∈ {int,real}    Γ ⊢ e₂ : int
  ───────────────────────────────────────────  (POW)
      Γ ⊢ (e₁ e₂ ^) : T
```

## Regras Relacionais

```
  Γ ⊢ e₁ : T    Γ ⊢ e₂ : T    T ∈ {int,real}
  op ∈ {>, <, >=, <=, ==, !=}
  ──────────────────────────────────────────  (REL)
      Γ ⊢ (e₁ e₂ op) : bool
```

## Regras de Memória

```
  Γ ⊢ e : T    T ∈ {int, real}
  ──────────────────────────────  (MEM-STORE)
  Γ[x ↦ T] ⊢ (e x MEM) : T

  x ∈ dom(Γ)    Γ(x) = T
  ────────────────────────  (MEM-LOAD)
       Γ ⊢ (x) : T

  Γ ⊢ n : int    resultado(i - n) = T
  ───────────────────────────────────  (RES)
       Γ ⊢ (n RES) : T
```

## Regras de Controle

```
  Γ ⊢ cond : bool    Γ ⊢ e₁ : T    Γ ⊢ e₂ : T
  ─────────────────────────────────────────────  (IF)
       Γ ⊢ (cond e₁ e₂ IF) : T

  Γ ⊢ cond : bool    Γ ⊢ corpo : T
  ──────────────────────────────────  (FOR)
      Γ ⊢ (cond corpo FOR) : T
```

## Função de Promoção

```
promover(T₁, T₂) = real  se T₁ = real ∨ T₂ = real
                   int   se T₁ = int  ∧ T₂ = int
```
