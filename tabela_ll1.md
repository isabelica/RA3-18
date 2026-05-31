# Tabela de Analise LL(1)

| Nao-Terminal | != | % | ( | ) | * | + | - | / | < | <= | == | > | >= | ^ | for | if | num | res | var | &#124; | $ |
|--------------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|
| P |  |  | P -> ( CORPO ) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| CORPO | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' |  | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' | CORPO -> E CORPO' |  |
| CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> epsilon | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' | CORPO' -> E CORPO' |  |
| E | E -> OP | E -> OP | E -> E_ARITIMETICO |  | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> OP | E -> E_ESPECIAL | E -> E_ESPECIAL | E -> E_ARITIMETICO | E -> E_ESPECIAL | E -> E_ESPECIAL | E -> OP |  |
| E_ARITIMETICO |  |  | E_ARITIMETICO -> P |  |  |  |  |  |  |  |  |  |  |  |  |  | E_ARITIMETICO -> num |  |  |  |  |
| E_ESPECIAL |  |  |  |  |  |  |  |  |  |  |  |  |  |  | E_ESPECIAL -> for | E_ESPECIAL -> if |  | E_ESPECIAL -> res | E_ESPECIAL -> var |  |  |
| OP | OP -> != | OP -> % |  |  | OP -> * | OP -> + | OP -> - | OP -> / | OP -> < | OP -> <= | OP -> == | OP -> > | OP -> >= | OP -> ^ |  |  |  |  |  | OP -> &#124; |  |
