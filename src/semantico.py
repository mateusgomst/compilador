from ast_nodes import (Programa, Atribuicao, Print, If, While, Condicao,
                       BinOp, Num, Var, Neg)
from erros import ErroSemantico


class AnalisadorSemantico:
    def __init__(self):
        # variáveis que já apareceram à esquerda de uma atribuição, na ordem do texto
        self.definidas = set()

    def analisar(self, programa):
        self.visitar_lista(programa.comandos)

    def visitar_lista(self, lista):
        for no in lista:
            self.visitar(no)

    def visitar(self, no):
        if isinstance(no, Atribuicao):
            # a expressão é verificada antes de definir o nome (x = x + 1 sem x antes é erro)
            self.visitar(no.expr)
            self.definidas.add(no.nome)
        elif isinstance(no, Print):
            self.visitar(no.expr)
        elif isinstance(no, If):
            self.visitar(no.cond)
            self.visitar_lista(no.bloco)
            self.visitar_lista(no.senao)
        elif isinstance(no, While):
            self.visitar(no.cond)
            self.visitar_lista(no.bloco)
        elif isinstance(no, Condicao):
            self.visitar(no.esq)
            self.visitar(no.dir)
        elif isinstance(no, BinOp):
            self.visitar(no.esq)
            self.visitar(no.dir)
            if no.op == '/' and isinstance(no.dir, Num) and no.dir.valor == 0:
                raise ErroSemantico("divisão por zero", no.linha, no.coluna)
        elif isinstance(no, Neg):
            self.visitar(no.expr)
        elif isinstance(no, Var):
            if no.nome not in self.definidas:
                raise ErroSemantico(
                    "variável '%s' usada antes de receber valor" % no.nome,
                    no.linha, no.coluna)


def analisar(programa):
    AnalisadorSemantico().analisar(programa)
