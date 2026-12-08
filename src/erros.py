class ErroCompilacao(Exception):
    rotulo = 'Erro'

    def __init__(self, mensagem, linha, coluna):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna

    def __str__(self):
        return "%s [linha %d, coluna %d]: %s" % (
            self.rotulo, self.linha, self.coluna, self.mensagem)


class ErroLexico(ErroCompilacao):
    rotulo = 'Erro léxico'


class ErroSintatico(ErroCompilacao):
    rotulo = 'Erro sintático'


class ErroSemantico(ErroCompilacao):
    rotulo = 'Erro semântico'


class ErroExecucao(ErroCompilacao):
    rotulo = 'Erro de execução'
