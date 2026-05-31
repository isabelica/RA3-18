# Gramatica da Linguagem (EBNF)

P -> ( CORPO )

CORPO -> E CORPO'

CORPO' -> E CORPO'
       | epsilon

E -> E_ARITIMETICO
  | E_ESPECIAL
  | OP

E_ARITIMETICO -> num
              | P

E_ESPECIAL -> var
           | res
           | if
           | for

OP -> +
   | -
   | *
   | %
   | /
   | |
   | ^
   | >
   | <
   | >=
   | <=
   | ==
   | !=

