import math

from ast_nodes import (Atribuicao, Print, If, While, Condicao,
                       BinOp, Num, Var, Neg)
from erros import ErroExecucao


def formatar(valor):
    # valor sem parte fracionária sai sem '.0'
    if isinstance(valor, float) and math.isfinite(valor) and valor.is_integer():
        return str(int(valor))
    return str(valor)


class Interpretador:
    def __init__(self):
        # tabela de símbolos em tempo de execução: nome -> valor
        self.variaveis = {}

    def executar(self, programa):
        self.executar_lista(programa.comandos)

    def executar_lista(self, lista):
        for no in lista:
            self.executar_comando(no)

    def executar_comando(self, no):
        if isinstance(no, Atribuicao):
            self.variaveis[no.nome] = self.avaliar(no.expr)
        elif isinstance(no, Print):
            print(formatar(self.avaliar(no.expr)))
        elif isinstance(no, If):
            if self.avaliar_condicao(no.cond):
                self.executar_lista(no.bloco)
            else:
                self.executar_lista(no.senao)
        elif isinstance(no, While):
            while self.avaliar_condicao(no.cond):
                self.executar_lista(no.bloco)

    def avaliar_condicao(self, cond):
        esq = self.avaliar(cond.esq)
        dir = self.avaliar(cond.dir)
        if cond.op == '<':
            return esq < dir
        if cond.op == '>':
            return esq > dir
        if cond.op == '<=':
            return esq <= dir
        if cond.op == '>=':
            return esq >= dir
        if cond.op == '==':
            return esq == dir
        return esq != dir

    def avaliar(self, no):
        if isinstance(no, Num):
            return no.valor
        if isinstance(no, Var):
            # a análise estática segue a ordem do texto, então um if que não
            # executou pode deixar a variável sem valor
            if no.nome not in self.variaveis:
                raise ErroExecucao(
                    "variável '%s' usada antes de receber valor" % no.nome,
                    no.linha, no.coluna)
            return self.variaveis[no.nome]
        if isinstance(no, Neg):
            return -self.avaliar(no.expr)
        if isinstance(no, BinOp):
            esq = self.avaliar(no.esq)
            dir = self.avaliar(no.dir)
            if no.op == '+':
                return esq + dir
            if no.op == '-':
                return esq - dir
            if no.op == '*':
                return esq * dir
            if dir == 0:
                raise ErroExecucao("divisão por zero", no.linha, no.coluna)
            try:
                return esq / dir
            except OverflowError:
                raise ErroExecucao("resultado grande demais", no.linha, no.coluna)


def executar(programa):
    Interpretador().executar(programa)
