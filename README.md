# Analisador Semântico — Fase 3

**Instituição:** PUC-PR  
**Ano:** 2026  
**Disciplina:** Compiladores  
**Professor:** Frank Coelho de Alcantara

---

## Integrantes (ordem alfabética)

| Nome | GitHub |
|------|--------|
| Isabella Barbosa de Brito | [@isabelica](https://github.com/isabelica) |

**Nome do grupo no Canvas:** RA2 18

---

## Descrição da Linguagem

A linguagem implementada é uma linguagem de expressões em **notação polonesa reversa (RPN)**, onde cada expressão é delimitada por parênteses. O programa deve começar com `( START )` e terminar com `( END )`.

### Características

- **Precisão numérica:** todos os reais são tratados como `double` IEEE 754 (64 bits), usando instruções VFP do ARMv7.
- **Expressões aninhadas:** sem limite de profundidade — ex: `( (A B *) (C D +) + )`.
- **Comentários:** `*{ texto }*` em qualquer posição (linha inteira, inline, multilinha).

### Operadores

| Operador | Descrição | Tipos aceitos | Resultado |
|----------|-----------|---------------|-----------|
| `+` `-` `*` | Aritméticos básicos | `int`, `real` (promoção) | `int` ou `real` |
| `/` | Divisão inteira | ambos `int` | `int` |
| `%` | Resto inteiro | ambos `int` | `int` |
| `\|` | Divisão real | `int` ou `real` | `real` |
| `^` | Potenciação | base `int`/`real`, expoente `int` | tipo da base |
| `>` `<` `>=` `<=` `==` `!=` | Relacionais | `int` ou `real` | `bool` |

### Comandos Especiais

| Sintaxe | Descrição |
|---------|-----------|
| `( V MEM )` | Armazena o valor `V` na memória chamada `MEM`. Tipos `int` e `real` aceitos; `bool` proibido. |
| `( MEM )` | Carrega o valor armazenado em `MEM`. 0 se não declarada. |
| `( N RES )` | Retorna o resultado de N linhas atrás. N deve ser `int` ≥ 1. |
| `( cond e1 e2 IF )` | Se `cond` (bool) for verdadeiro, retorna `e1`; senão `e2`. Ramos devem ter o mesmo tipo. |
| `( cond corpo FOR )` | Enquanto `cond` (bool) for verdadeiro, executa `corpo`. |

### Tipos Suportados

```
T ::= int | real | bool
```

### Regras de Escopo

- Cada arquivo representa um escopo de memória independente.
- Variáveis são declaradas com `(V MEM)` e visíveis globalmente no arquivo.
- Tipos são **estáticos e fortes**: uma vez declarado, o tipo de uma variável não pode mudar.
- `RES` é palavra reservada — não pode ser usada como nome de variável.
- Variáveis em maiúsculas: `A`, `VAR`, `CONTADOR`, etc.

---

## Exemplos de Programas

### Válido

```
( START )
*{ Operações básicas }*
( 10 5 + )           *{ int + int = int }*
( 3.14 2.0 * )       *{ real * int = real }*
( 50 A )             *{ declara A = 50 (int) }*
( A 10 > )           *{ bool: A > 10 }*
( ( A 10 > ) ( A 2 * ) ( 0 A + ) IF )  *{ IF válido }*
( ( A 100 < ) ( A 1 + ) FOR )           *{ FOR válido }*
( END )
```

### Inválido — Erros Semânticos

```
( START )
( Z 5 + )              *{ ERRO: Z não declarada }*
( ( 1 2 > ) W )        *{ ERRO: MEM com booleano }*
( 5 ( 1 2 + ) ( 3 4 + ) IF )  *{ ERRO: condição não é bool }*
( 3.14 2.0 / )         *{ ERRO: / requer ambos int }*
( END )
```

---

## Tipos Suportados e Regras de Combinação

| Operação | int op int | real op int | int op real | real op real |
|----------|:----------:|:-----------:|:-----------:|:------------:|
| `+ - *`  | int        | real        | real        | real         |
| `/  %`   | int        | erro        | erro        | erro         |
| `\|`     | real       | real        | real        | real         |
| `^`      | tipo base  | tipo base   | (exp∉int)   | (exp∉int)    |
| relacionais | bool    | bool        | bool        | bool         |

---

## Instruções para Executar

### Requisitos

- Python 3.10 ou superior
- Sem dependências externas

### Execução principal

```bash
python AnalisadorSemantico.py teste1.txt
python AnalisadorSemantico.py teste2.txt
python AnalisadorSemantico.py teste3.txt
```

### Testes unitários

```bash
python testes.py
```

### Depuração

Para depurar, inspecione os arquivos gerados após a execução:

- **`erros_semanticos.md`** — lista completa de erros com linha e causa
- **`tabela_simbolos.md`** — variáveis declaradas, tipos e linhas de uso
- **`arvore_sintatica.md`** — árvore com tipos anotados em cada nó
- **`arvore_linha_N.json`** — árvore em JSON para inspeção programática

Para rastrear um erro específico:
1. Veja em `erros_semanticos.md` a linha e a mensagem
2. Abra `arvore_linha_N.json` para ver a árvore daquela linha
3. Verifique `tabela_simbolos.md` para ver o estado das variáveis

---

## Arquivos Gerados

| Arquivo | Descrição |
|---------|-----------|
| `gramatica.md` | Regras de produção EBNF da gramática |
| `first_follow.md` | Conjuntos FIRST, FOLLOW e NULLABLE |
| `tabela_ll1.md` | Tabela de análise LL(1) |
| `arvore_sintatica.md` | Árvore sintática atribuída (com tipos) |
| `arvore_linha_N.json` | Árvore JSON por linha |
| `tabela_simbolos.md` | Tabela de símbolos (variáveis, tipos, linhas) |
| `erros_semanticos.md` | Relatório de erros semânticos |
| `julgamento_tipos.md` | Sistema de tipos em cálculo de sequentes |
| `programa_N.s` | Código Assembly ARMv7 (double IEEE 754 via VFP) |

---

## Tabela de Símbolos

A tabela de símbolos registra, para cada variável declarada:

- **Nome** — identificador em maiúsculas
- **Tipo** — `int` ou `real` (inferido no momento da declaração via `(V MEM)`)
- **Linha de declaração** — linha do arquivo onde foi declarada
- **Linhas de uso** — todas as linhas onde a variável foi lida

Exemplo de `tabela_simbolos.md`:

| Nome | Tipo | Linha Declaração | Linhas de Uso |
|------|------|:----------------:|---------------|
| `A` | `int` | 3 | 4, 5, 6 |
| `B` | `real` | 7 | 8, 9 |

---

## Árvore Sintática Atribuída

Cada nó da árvore recebe um atributo de tipo após a análise semântica. Exemplo para `( 3.14 2.0 + )`:

```
P : real
  ( (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        3.14 : real (terminal)
    CORPO' : real
      E : real
        E_ARITIMETICO : real
          2.0 : real (terminal)
      CORPO' : real
        E : real
          OP : op
            + (terminal)
        CORPO'
  ) (terminal)
```

---

## Organização dos Módulos

| Módulo | Responsabilidade |
|--------|-----------------|
| `leitor.py` | Léxico (AFD), remoção de comentários, validação START/END |
| `gramatica.py` | Gramática LL(1), FIRST/FOLLOW, tabela de análise |
| `analisador.py` | Parser LL(1) com construção da árvore sintática |
| `arvore.py` | Geração e serialização da árvore |
| `modelos.py` | Estruturas de dados (NoArvore, Derivacao, Gramatica) |
| `semantico.py` | Tabela de símbolos, inferência de tipos, regras semânticas |
| `documentacao.py` | Geração dos artefatos Markdown e JSON |
| `assembly.py` | Gerador de Assembly ARMv7 com VFP (double IEEE 754) |
| `AnalisadorSemantico.py` | Ponto de entrada — coordena o pipeline completo |
| `testes.py` | Suite de 67 testes unitários (7 categorias) |

---

## Última Execução

Os artefatos presentes neste repositório foram gerados com:

```bash
python AnalisadorSemantico.py teste1.txt
```

Este é o arquivo que contém apenas programas semanticamente válidos, utilizado para gerar a árvore atribuída, tabela de símbolos e código Assembly final.
