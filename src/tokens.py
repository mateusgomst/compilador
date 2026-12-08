# Tipos de token: palavras reservadas e símbolos usam o próprio texto como tipo.
PALAVRAS_RESERVADAS = {
    'if': 'if',
    'else': 'else',
    'while': 'while',
    'print': 'print',
}

ID = 'ID'
NUM = 'NUM'
EOF = 'EOF'


class Token:
    def __init__(self, tipo, lexema, linha, coluna):
        self.tipo = tipo
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna

    def __repr__(self):
        return "Token(%r, %r, %d, %d)" % (
            self.tipo, self.lexema, self.linha, self.coluna)
