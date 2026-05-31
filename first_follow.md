# Conjuntos FIRST e FOLLOW

## Conjunto NULLABLE

```
NULLABLE = { CORPO' }
```

## Conjuntos FIRST

```
FIRST(P) = { ( }
FIRST(CORPO) = { != % ( * + - / < <= == > >= ^ for if num res var | }
FIRST(CORPO') = { != % ( * + - / < <= == > >= ^ for if num res var vazio | }
FIRST(E) = { != % ( * + - / < <= == > >= ^ for if num res var | }
FIRST(E_ARITIMETICO) = { ( num }
FIRST(E_ESPECIAL) = { for if res var }
FIRST(OP) = { != % * + - / < <= == > >= ^ | }
```

## Conjuntos FOLLOW

```
FOLLOW(P) = { != $ % ( ) * + - / < <= == > >= ^ for if num res var | }
FOLLOW(CORPO) = { ) }
FOLLOW(CORPO') = { ) }
FOLLOW(E) = { != % ( ) * + - / < <= == > >= ^ for if num res var | }
FOLLOW(E_ARITIMETICO) = { != % ( ) * + - / < <= == > >= ^ for if num res var | }
FOLLOW(E_ESPECIAL) = { != % ( ) * + - / < <= == > >= ^ for if num res var | }
FOLLOW(OP) = { != % ( ) * + - / < <= == > >= ^ for if num res var | }
```
