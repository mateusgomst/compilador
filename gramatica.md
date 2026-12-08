# Gramática da MiniCalc

Os nomes dos não terminais são os mesmos das funções do `src/parser.py`. Na gramática, `expr'` e `termo'` aparecem como `expr_linha` e `termo_linha`.

## 1. Tokens

| Token | Padrão | Exemplos |
|---|---|---|
| `if`, `else`, `while`, `print` | a própria palavra (palavra reservada) | `while` |
| `ID` | `[a-zA-Z_][a-zA-Z0-9_]*`, se não for palavra reservada | `soma`, `i`, `whilex` |
| `NUM` | `[0-9]+(\.[0-9]+)?` | `10`, `3.14` |
| `+` `-` `*` `/` | operadores aritméticos | |
| `<` `>` `<=` `>=` `==` `!=` | operadores relacionais | |
| `=` | atribuição | |
| `(` `)` `{` `}` `;` | delimitadores | |
| `EOF` | fim da entrada | |

Ignorados: espaços, tabs, quebras de linha e comentário `//` até o fim da linha.
Erros léxicos: qualquer outro caractere, `!` sem `=` depois e `.` sem dígito depois (`3.`).

## 2. Gramática (BNF)

```
programa    → comandos EOF
comandos    → comando comandos | ε
comando     → ID '=' expr ';'
            | 'print' '(' expr ')' ';'
            | 'if' '(' cond ')' bloco senao
            | 'while' '(' cond ')' bloco
senao       → 'else' bloco | ε
bloco       → '{' comandos '}'

cond        → expr relop expr
relop       → '<' | '>' | '<=' | '>=' | '==' | '!='

expr        → termo expr_linha
expr_linha  → '+' termo expr_linha | '-' termo expr_linha | ε
termo       → fator termo_linha
termo_linha → '*' fator termo_linha | '/' fator termo_linha | ε
fator       → NUM | ID | '(' expr ')' | '-' fator
```

Símbolo inicial: `programa`.

## 3. Precedência e associatividade

A precedência vem dos níveis da gramática: `expr` trata `+` e `-`, `termo` trata `*` e `/`, `fator` trata número, variável, parênteses e menos unário. Um operador de nível mais baixo só aparece depois que os de nível mais alto já foram agrupados, então `*` e `/` ficam mais fundo na árvore e são calculados antes.

Em `2 + 3 * 4`, o `3 * 4` é um único `termo` filho da soma. Por isso o resultado é 14 e não 20.

A associatividade é à esquerda: `expr_linha` e `termo_linha` repetem a operação e o parser acumula o `BinOp` da esquerda para a direita. `10 - 4 - 3` vira `(10 - 4) - 3 = 3`.

O menos unário (`fator → '-' fator`) liga mais forte que `*`: `2 * -(1 + 2)` dá -6.

Cada frase tem uma única árvore, então a gramática não é ambígua.

## 4. Recursão à esquerda

Versão natural, com recursão à esquerda:

```
expr  → expr '+' termo | expr '-' termo | termo
termo → termo '*' fator | termo '/' fator | fator
```

Num parser descendente, `expr()` começaria chamando `expr()` sem consumir nenhum token e entraria em recursão infinita. Além disso, as duas primeiras produções de `expr` começam com o mesmo símbolo, então não dá para escolher só olhando o token atual.

Transformação, para `A → A α | β`:

```
A  → β A'
A' → α A' | ε
```

Aplicada a `expr` (α = `'+' termo` ou `'-' termo`, β = `termo`) e a `termo` (α = `'*' fator` ou `'/' fator`, β = `fator`):

```
expr        → termo expr_linha
expr_linha  → '+' termo expr_linha | '-' termo expr_linha | ε
termo       → fator termo_linha
termo_linha → '*' fator termo_linha | '/' fator termo_linha | ε
```

A linguagem reconhecida é a mesma. As demais regras não têm recursão à esquerda, direta ou indireta: `fator → '-' fator` consome o `-` antes de recursar.

## 5. FIRST e FOLLOW

Calculados por ponto fixo (os conjuntos foram recalculados com um script e batem com a tabela do `SUGESTAO.md`). `$` marca o fim da entrada; `EOF` é o token que o lexer coloca no fim e aparece em FOLLOW de `comandos`.

Abreviações: REL = `<` `>` `<=` `>=` `==` `!=`; INICIO_CMD = `ID` `print` `if` `while`; INICIO_EXPR = `NUM` `ID` `(` `-`.

| Não terminal | FIRST | FOLLOW |
|---|---|---|
| programa | INICIO_CMD, `EOF` | `$` |
| comandos | INICIO_CMD, ε | `EOF`, `}` |
| comando | INICIO_CMD | INICIO_CMD, `EOF`, `}` |
| senao | `else`, ε | INICIO_CMD, `EOF`, `}` |
| bloco | `{` | `else`, INICIO_CMD, `EOF`, `}` |
| cond | INICIO_EXPR | `)` |
| relop | REL | INICIO_EXPR |
| expr | INICIO_EXPR | `;` `)` REL |
| expr_linha | `+` `-` ε | `;` `)` REL |
| termo | INICIO_EXPR | `+` `-` `;` `)` REL |
| termo_linha | `*` `/` ε | `+` `-` `;` `)` REL |
| fator | INICIO_EXPR | `*` `/` `+` `-` `;` `)` REL |

`FOLLOW(expr)` vem de três lugares: `;` (atribuição), `)` (em `print(expr)`, em `cond` e em `'(' expr ')'`) e REL (o primeiro `expr` de `cond` é seguido de `relop`).

## 6. Prova de que é LL(1)

Condição: para cada não terminal `A` com produções `A → α | β`, FIRST(α) e FIRST(β) são disjuntos, e se alguma produção deriva ε, FIRST(A) ∩ FOLLOW(A) = ∅ (cada alternativa é testada pelo conjunto de seleção: FIRST(α), mais FOLLOW(A) se α deriva ε).

| Não terminal | Conjuntos de seleção das produções | Disjuntos? |
|---|---|---|
| programa | uma produção | sim |
| comandos | `comando comandos`: INICIO_CMD. `ε`: FOLLOW = {`EOF`, `}`} | sim |
| comando | `ID`, `print`, `if`, `while` (um por produção) | sim |
| senao | `else bloco`: {`else`}. `ε`: FOLLOW = INICIO_CMD, `EOF`, `}` | sim, `else` não está em FOLLOW(senao) |
| bloco | uma produção | sim |
| cond | uma produção | sim |
| relop | seis tokens diferentes | sim |
| expr | uma produção | sim |
| expr_linha | `+`; `-`; `ε`: `;` `)` REL | sim |
| termo | uma produção | sim |
| termo_linha | `*`; `/`; `ε`: `+` `-` `;` `)` REL | sim |
| fator | `NUM`; `ID`; `(`; `-` | sim |

O caso delicado é o `senao` (o "else pendente"): `else` está em FIRST(senao) e não está em FOLLOW(senao), porque `bloco` sempre termina em `}` e nenhum comando começa com `else`. O `else` sempre pertence ao `if` mais próximo e o parser escolhe `senao → 'else' bloco` quando o token atual é `else`, sem ambiguidade.

Nenhuma célula da tabela de análise tem duas produções, então a gramática é LL(1).

## 7. Derivação mais à esquerda de `x = 2 + 3 * 4;`

```
programa
⇒ comandos EOF
⇒ comando comandos EOF
⇒ ID '=' expr ';' comandos EOF
⇒ ID '=' termo expr_linha ';' comandos EOF
⇒ ID '=' fator termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM expr_linha ';' comandos EOF                          (termo_linha → ε)
⇒ ID '=' NUM '+' termo expr_linha ';' comandos EOF
⇒ ID '=' NUM '+' fator termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM '+' NUM termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM '+' NUM '*' fator termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM '+' NUM '*' NUM termo_linha expr_linha ';' comandos EOF
⇒ ID '=' NUM '+' NUM '*' NUM expr_linha ';' comandos EOF          (termo_linha → ε)
⇒ ID '=' NUM '+' NUM '*' NUM ';' comandos EOF                     (expr_linha → ε)
⇒ ID '=' NUM '+' NUM '*' NUM ';' EOF                              (comandos → ε)
```

Árvore sintática:

```
programa
├── comandos
│   ├── comando
│   │   ├── ID (x)
│   │   ├── =
│   │   ├── expr
│   │   │   ├── termo
│   │   │   │   ├── fator
│   │   │   │   │   └── NUM (2)
│   │   │   │   └── termo_linha
│   │   │   │       └── ε
│   │   │   └── expr_linha
│   │   │       ├── +
│   │   │       ├── termo
│   │   │       │   ├── fator
│   │   │       │   │   └── NUM (3)
│   │   │       │   └── termo_linha
│   │   │       │       ├── *
│   │   │       │       ├── fator
│   │   │       │       │   └── NUM (4)
│   │   │       │       └── termo_linha
│   │   │       │           └── ε
│   │   │       └── expr_linha
│   │   │           └── ε
│   │   └── ;
│   └── comandos
│       └── ε
└── EOF
```

## 8. Funções do parser

Uma função por não terminal, com o mesmo nome: `programa`, `comandos`, `comando`, `senao`, `bloco`, `cond`, `relop`, `expr`, `expr_linha`, `termo`, `termo_linha`, `fator`. Cada função escolhe a produção olhando só o token atual, usando os conjuntos acima.
