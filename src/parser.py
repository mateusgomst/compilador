from ast_nodes import (Programa, Atribuicao, Print, If, While, Condicao,
                       BinOp, Num, Var, Neg)
from erros import ErroSintatico
from tokens import ID, NUM, EOF

INICIO_COMANDO = ('ID', 'print', 'if', 'while')
INICIO_EXPR = ('NUM', 'ID', '(', '-')
RELACIONAIS = ('<', '>', '<=', '>=', '==', '!=')


def nome_esperado(tipo):
    if tipo == ID:
        return 'identificador'
    if tipo == EOF:
        return 'fim do arquivo'
    return "'%s'" % tipo


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    @property
    def atual(self):
        return self.tokens[self.pos]

    def consumir(self, tipo):
        t = self.atual
        if t.tipo != tipo:
            self.erro(nome_esperado(tipo))
        # nunca avança além do EOF
        if t.tipo != EOF:
            self.pos += 1
        return t

    def erro(self, esperado):
        t = self.atual
        if t.tipo == EOF:
            encontrado = 'fim do arquivo'
        else:
            encontrado = "'%s'" % t.lexema
        raise ErroSintatico("esperado %s, encontrado %s" % (esperado, encontrado),
                            t.linha, t.coluna)

    def analisar(self):
        return self.programa()

    # programa -> comandos EOF
    def programa(self):
        t = self.atual
        lista = self.comandos()
        if self.atual.tipo != EOF:
            # token fora de FIRST(comandos) e de EOF
            self.erro('comando ou fim do arquivo')
        self.consumir(EOF)
        return Programa(lista, t.linha, t.coluna)

    # comandos -> comando comandos | ε   (a recursão final vira um laço)
    def comandos(self):
        lista = []
        while self.atual.tipo in INICIO_COMANDO:
            lista.append(self.comando())
        return lista

    def comando(self):
        t = self.atual
        if t.tipo == ID:
            # comando -> ID '=' expr ';'
            self.consumir(ID)
            self.consumir('=')
            e = self.expr()
            self.consumir(';')
            return Atribuicao(t.lexema, e, t.linha, t.coluna)
        if t.tipo == 'print':
            # comando -> 'print' '(' expr ')' ';'
            self.consumir('print')
            self.consumir('(')
            e = self.expr()
            self.consumir(')')
            self.consumir(';')
            return Print(e, t.linha, t.coluna)
        if t.tipo == 'if':
            # comando -> 'if' '(' cond ')' bloco senao
            self.consumir('if')
            self.consumir('(')
            c = self.cond()
            self.consumir(')')
            corpo = self.bloco()
            outro = self.senao()
            return If(c, corpo, outro, t.linha, t.coluna)
        if t.tipo == 'while':
            # comando -> 'while' '(' cond ')' bloco
            self.consumir('while')
            self.consumir('(')
            c = self.cond()
            self.consumir(')')
            corpo = self.bloco()
            return While(c, corpo, t.linha, t.coluna)
        self.erro('comando')

    # senao -> 'else' bloco | ε
    def senao(self):
        if self.atual.tipo == 'else':
            self.consumir('else')
            return self.bloco()
        return []

    # bloco -> '{' comandos '}'
    def bloco(self):
        self.consumir('{')
        lista = self.comandos()
        self.consumir('}')
        return lista

    # cond -> expr relop expr
    def cond(self):
        esq = self.expr()
        op = self.relop()
        dir = self.expr()
        return Condicao(op.tipo, esq, dir, op.linha, op.coluna)

    # relop -> '<' | '>' | '<=' | '>=' | '==' | '!='
    def relop(self):
        if self.atual.tipo in RELACIONAIS:
            return self.consumir(self.atual.tipo)
        self.erro('operador relacional')

    # expr -> termo expr_linha
    def expr(self):
        esq = self.termo()
        return self.expr_linha(esq)

    # expr_linha -> '+' termo expr_linha | '-' termo expr_linha | ε
    # esq é o que já foi lido: acumula à esquerda (associatividade);
    # a recursão final da regra vira um laço
    def expr_linha(self, esq):
        while self.atual.tipo in ('+', '-'):
            op = self.consumir(self.atual.tipo)
            dir = self.termo()
            esq = BinOp(op.tipo, esq, dir, op.linha, op.coluna)
        return esq

    # termo -> fator termo_linha
    def termo(self):
        esq = self.fator()
        return self.termo_linha(esq)

    # termo_linha -> '*' fator termo_linha | '/' fator termo_linha | ε
    def termo_linha(self, esq):
        while self.atual.tipo in ('*', '/'):
            op = self.consumir(self.atual.tipo)
            dir = self.fator()
            esq = BinOp(op.tipo, esq, dir, op.linha, op.coluna)
        return esq

    # fator -> NUM | ID | '(' expr ')' | '-' fator
    def fator(self):
        t = self.atual
        if t.tipo == NUM:
            self.consumir(NUM)
            if '.' in t.lexema:
                valor = float(t.lexema)
            else:
                valor = int(t.lexema)
            return Num(valor, t.linha, t.coluna)
        if t.tipo == ID:
            self.consumir(ID)
            return Var(t.lexema, t.linha, t.coluna)
        if t.tipo == '(':
            self.consumir('(')
            e = self.expr()
            self.consumir(')')
            return e
        if t.tipo == '-':
            self.consumir('-')
            return Neg(self.fator(), t.linha, t.coluna)
        self.erro('expressão')


def imprimir_ast(no, nivel=0):
    recuo = '  ' * nivel
    nome = type(no).__name__
    if isinstance(no, Programa):
        print(recuo + nome)
        imprimir_lista(no.comandos, nivel + 1)
    elif isinstance(no, Atribuicao):
        print("%s%s %s" % (recuo, nome, no.nome))
        imprimir_ast(no.expr, nivel + 1)
    elif isinstance(no, Print):
        print(recuo + nome)
        imprimir_ast(no.expr, nivel + 1)
    elif isinstance(no, If):
        print(recuo + nome)
        imprimir_ast(no.cond, nivel + 1)
        print(recuo + '  Bloco')
        imprimir_lista(no.bloco, nivel + 2)
        if no.senao:
            print(recuo + '  Senao')
            imprimir_lista(no.senao, nivel + 2)
    elif isinstance(no, While):
        print(recuo + nome)
        imprimir_ast(no.cond, nivel + 1)
        print(recuo + '  Bloco')
        imprimir_lista(no.bloco, nivel + 2)
    elif isinstance(no, (Condicao, BinOp)):
        print("%s%s %s" % (recuo, nome, no.op))
        imprimir_ast(no.esq, nivel + 1)
        imprimir_ast(no.dir, nivel + 1)
    elif isinstance(no, Num):
        print("%s%s %s" % (recuo, nome, no.valor))
    elif isinstance(no, Var):
        print("%s%s %s" % (recuo, nome, no.nome))
    elif isinstance(no, Neg):
        print(recuo + nome)
        imprimir_ast(no.expr, nivel + 1)


def imprimir_lista(lista, nivel):
    for no in lista:
        imprimir_ast(no, nivel)
