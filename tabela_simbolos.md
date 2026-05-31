# Tabela de Símbolos

## Variáveis Declaradas

| Nome | Tipo | Linha Declaração | Linhas de Uso |
|------|------|:----------------:|---------------|
| `A` | `int` | 8 | 10, 12, 14, 16, 18 |
| `B` | `real` | 9 | 13, 15, 18 |

## Regras de Escopo

- Cada arquivo representa um escopo independente.
- Variáveis declaradas com `(V MEM)` são visíveis em todo o programa.
- Tipos são estáticos e fortes: uma vez declarado, o tipo não muda.
- Uso de variável não declarada é erro semântico.
- `RES` é keyword reservada (não pode ser nome de variável).
