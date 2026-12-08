# MiniCalc

Interpretador da MiniCalc, uma linguagem imperativa pequena com variáveis numéricas, `print`, `if/else` e `while`. O programa lê um arquivo `.txt`, analisa (léxico, sintático, semântico) e executa. Para no primeiro erro.

## Requisitos

Python 3.10 ou mais novo, só com a biblioteca padrão. No Linux também dá para usar o binário `minicalc` (gerado por `make binario` em `dist/`), que não precisa de Python.

## Como executar

```
./minicalc programa.txt
python3 src/main.py programa.txt
```

Sem argumento, ou com arquivo que não existe, o programa mostra uma mensagem e sai com código 1.

## Opções

- `--tokens`: mostra um token por linha (`linha:coluna  TIPO  'lexema'`) e não executa.
- `--ast`: mostra a árvore sintática, com 2 espaços de recuo por nível, e não executa.

## A linguagem

- Variáveis recebem número (inteiro ou decimal) com `nome = expr;`. Nomes: letra ou `_`, depois letras, dígitos ou `_`.
- Operadores: `+ - * /`, menos unário e parênteses. `*` e `/` têm precedência sobre `+` e `-`.
- Comparações: `< > <= >= == !=`, só dentro de `if` e `while`.
- `print(expr);` mostra o valor; número sem parte fracionária sai sem `.0`.
- `if (cond) { ... }` com `else { ... }` opcional; `while (cond) { ... }`. As chaves são obrigatórias.
- Comentário: `//` até o fim da linha.

Exemplo (`exemplos/validos/soma.txt`):

```
// soma de 1 a 5
soma = 0;
i = 1;
while (i <= 5) {
    soma = soma + i;
    i = i + 1;
}
print(soma);
if (soma > 10) {
    print(1);
} else {
    print(0);
}
```

Saída:

```
15
1
```

A gramática completa, com FIRST e FOLLOW, está em `gramatica.md`.

## Testes

```
python3 testes/run_tests.py
```

Roda cada `.txt` de `exemplos/` que tenha um `.esperado` ao lado, compara a saída (stdout e stderr) e termina com `N/N OK`. Sai com código 1 se algum falhar. Também: `make test`.

## Estrutura

- `src/main.py`: linha de comando; roda as fases em ordem.
- `src/tokens.py`: tipos de token e classe `Token`.
- `src/erros.py`: classes dos erros.
- `src/lexer.py`: analisador léxico (à mão, caractere por caractere).
- `src/ast_nodes.py`: nós da árvore sintática.
- `src/parser.py`: analisador sintático descendente recursivo preditivo e impressão da AST.
- `src/semantico.py`: verificação de variáveis e divisão por zero literal.
- `src/interpretador.py`: execução percorrendo a AST.
- `exemplos/validos/` e `exemplos/invalidos/`: programas e saídas esperadas.
- `testes/run_tests.py`: testes automatizados.
- `gramatica.md`: gramática, FIRST/FOLLOW e prova LL(1).
- `relatorio/`: relatório em PDF.

## Mensagens de erro

Uma só mensagem, em stderr, com linha e coluna (começam em 1). Código de saída 1.

```
Erro léxico [linha 2, coluna 7]: caractere '@' inesperado
Erro sintático [linha 2, coluna 1]: esperado ';', encontrado 'print'
Erro semântico [linha 2, coluna 5]: variável 'w' usada antes de receber valor
Erro de execução [linha 3, coluna 9]: divisão por zero
```
