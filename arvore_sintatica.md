## Árvore Sintática Atribuída — Linha 1

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        10 : int (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          5 : int (terminal)
      CORPO' : int
        E : int
          OP : 
            + :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 2

```
P : real
  ( :  (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        20.5 : real (terminal)
    CORPO' : real
      E : real
        E_ARITIMETICO : real
          4 : int (terminal)
      CORPO' : real
        E : real
          OP : 
            - :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 3

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        7 : int (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          3 : int (terminal)
      CORPO' : int
        E : int
          OP : 
            * :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 4

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        15 : int (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          3 : int (terminal)
      CORPO' : int
        E : int
          OP : 
            / :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 5

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        22 : int (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          7 : int (terminal)
      CORPO' : int
        E : int
          OP : 
            % :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 6

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        2 : int (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          8 : int (terminal)
      CORPO' : int
        E : int
          OP : 
            ^ :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 7

```
P : real
  ( :  (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        100.0 : real (terminal)
    CORPO' : real
      E : real
        E_ARITIMETICO : real
          4.0 : real (terminal)
      CORPO' : real
        E : real
          OP : 
            | :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 8

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        50 : int (terminal)
    CORPO' : int
      E : int
        E_ESPECIAL : int
          A : int (terminal)
      CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 9

```
P : real
  ( :  (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        3.14 : real (terminal)
    CORPO' : real
      E : real
        E_ESPECIAL : real
          B : real (terminal)
      CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 10

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ESPECIAL : int
        A : int (terminal)
    CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 11

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        1 : int (terminal)
    CORPO' : int
      E : int
        E_ESPECIAL : int
          RES :  (terminal)
      CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 12

```
P : bool
  ( :  (terminal)
  CORPO : bool
    E : bool
      E_ESPECIAL : bool
        A : int (terminal)
    CORPO' : bool
      E : bool
        E_ARITIMETICO : bool
          10 : int (terminal)
      CORPO' : bool
        E : bool
          OP : 
            > :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 13

```
P : bool
  ( :  (terminal)
  CORPO : bool
    E : bool
      E_ESPECIAL : bool
        B : real (terminal)
    CORPO' : bool
      E : bool
        E_ARITIMETICO : bool
          3.14 : real (terminal)
      CORPO' : bool
        E : bool
          OP : 
            == :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 14

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        P : int
          ( :  (terminal)
          CORPO : int
            E : int
              E_ESPECIAL : int
                A : int (terminal)
            CORPO' : int
              E : int
                E_ARITIMETICO : int
                  10 : int (terminal)
              CORPO' : int
                E : int
                  OP : 
                    > :  (terminal)
                CORPO' : 
          ) :  (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          P : int
            ( :  (terminal)
            CORPO : int
              E : int
                E_ESPECIAL : int
                  A : int (terminal)
              CORPO' : int
                E : int
                  E_ARITIMETICO : int
                    2 : int (terminal)
                CORPO' : int
                  E : int
                    OP : 
                      * :  (terminal)
                  CORPO' : 
            ) :  (terminal)
      CORPO' : int
        E : int
          E_ARITIMETICO : int
            P : int
              ( :  (terminal)
              CORPO : int
                E : int
                  E_ARITIMETICO : int
                    0 : int (terminal)
                CORPO' : int
                  E : int
                    E_ESPECIAL : int
                      A : int (terminal)
                  CORPO' : int
                    E : int
                      OP : 
                        + :  (terminal)
                    CORPO' : 
              ) :  (terminal)
        CORPO' : int
          E : int
            E_ESPECIAL : int
              IF :  (terminal)
          CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 15

```
P : real
  ( :  (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        P : real
          ( :  (terminal)
          CORPO : real
            E : real
              E_ESPECIAL : real
                B : real (terminal)
            CORPO' : real
              E : real
                E_ARITIMETICO : real
                  1.0 : real (terminal)
              CORPO' : real
                E : real
                  OP : 
                    > :  (terminal)
                CORPO' : 
          ) :  (terminal)
    CORPO' : real
      E : real
        E_ARITIMETICO : real
          P : real
            ( :  (terminal)
            CORPO : real
              E : real
                E_ESPECIAL : real
                  B : real (terminal)
              CORPO' : real
                E : real
                  E_ARITIMETICO : real
                    2.0 : real (terminal)
                CORPO' : real
                  E : real
                    OP : 
                      * :  (terminal)
                  CORPO' : 
            ) :  (terminal)
      CORPO' : real
        E : real
          E_ARITIMETICO : real
            P : real
              ( :  (terminal)
              CORPO : real
                E : real
                  E_ESPECIAL : real
                    B : real (terminal)
                CORPO' : real
                  E : real
                    E_ARITIMETICO : real
                      0.5 : real (terminal)
                  CORPO' : real
                    E : real
                      OP : 
                        | :  (terminal)
                    CORPO' : 
              ) :  (terminal)
        CORPO' : real
          E : real
            E_ESPECIAL : real
              IF :  (terminal)
          CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 16

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        P : int
          ( :  (terminal)
          CORPO : int
            E : int
              E_ESPECIAL : int
                A : int (terminal)
            CORPO' : int
              E : int
                E_ARITIMETICO : int
                  100 : int (terminal)
              CORPO' : int
                E : int
                  OP : 
                    < :  (terminal)
                CORPO' : 
          ) :  (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          P : int
            ( :  (terminal)
            CORPO : int
              E : int
                E_ARITIMETICO : int
                  P : int
                    ( :  (terminal)
                    CORPO : int
                      E : int
                        E_ESPECIAL : int
                          A : int (terminal)
                      CORPO' : int
                        E : int
                          E_ARITIMETICO : int
                            1 : int (terminal)
                        CORPO' : int
                          E : int
                            OP : 
                              + :  (terminal)
                          CORPO' : 
                    ) :  (terminal)
              CORPO' : int
                E : int
                  E_ESPECIAL : int
                    A : int (terminal)
                CORPO' : 
            ) :  (terminal)
      CORPO' : int
        E : int
          E_ESPECIAL : int
            FOR :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 17

```
P : int
  ( :  (terminal)
  CORPO : int
    E : int
      E_ARITIMETICO : int
        P : int
          ( :  (terminal)
          CORPO : int
            E : int
              E_ARITIMETICO : int
                3 : int (terminal)
            CORPO' : int
              E : int
                E_ARITIMETICO : int
                  4 : int (terminal)
              CORPO' : int
                E : int
                  OP : 
                    + :  (terminal)
                CORPO' : 
          ) :  (terminal)
    CORPO' : int
      E : int
        E_ARITIMETICO : int
          P : int
            ( :  (terminal)
            CORPO : int
              E : int
                E_ARITIMETICO : int
                  2 : int (terminal)
              CORPO' : int
                E : int
                  E_ARITIMETICO : int
                    5 : int (terminal)
                CORPO' : int
                  E : int
                    OP : 
                      * :  (terminal)
                  CORPO' : 
            ) :  (terminal)
      CORPO' : int
        E : int
          OP : 
            + :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

## Árvore Sintática Atribuída — Linha 18

```
P : real
  ( :  (terminal)
  CORPO : real
    E : real
      E_ARITIMETICO : real
        P : real
          ( :  (terminal)
          CORPO : real
            E : real
              E_ESPECIAL : real
                A : int (terminal)
            CORPO' : real
              E : real
                E_ESPECIAL : real
                  B : real (terminal)
              CORPO' : real
                E : real
                  OP : 
                    + :  (terminal)
                CORPO' : 
          ) :  (terminal)
    CORPO' : real
      E : real
        E_ARITIMETICO : real
          P : real
            ( :  (terminal)
            CORPO : real
              E : real
                E_ARITIMETICO : real
                  10 : int (terminal)
              CORPO' : real
                E : real
                  E_ARITIMETICO : real
                    2 : int (terminal)
                CORPO' : real
                  E : real
                    OP : 
                      / :  (terminal)
                  CORPO' : 
            ) :  (terminal)
      CORPO' : real
        E : real
          OP : 
            * :  (terminal)
        CORPO' : 
  ) :  (terminal)
```

