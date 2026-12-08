from erros import ErroLexico
from tokens import Token, PALAVRAS_RESERVADAS, ID, NUM, EOF

SIMBOLOS_SIMPLES = '+-*/<>=(){};'
# Símbolos que podem ter um segundo caractere '=' (lookahead de 1).
SIMBOLOS_COM_IGUAL = '<>=!'


class Lexer:
    def __init__(self, texto):
        self.texto = texto
        self.pos = 0
        self.linha = 1
        self.coluna = 1
        self.tokens = []

    def _olhar(self, deslocamento=0):
        i = self.pos + deslocamento
        if i < len(self.texto):
            return self.texto[i]
        return ''

    def _avancar(self):
        c = self.texto[self.pos]
        self.pos += 1
        if c == '\n':
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return c

    def _pular_comentario(self):
        # estado: depois de '//', consome até o fim da linha (sem o '\n')
        while self._olhar() != '' and self._olhar() != '\n':
            self._avancar()

    def _ler_numero(self):
        linha, coluna = self.linha, self.coluna
        lexema = ''
        while self._olhar().isascii() and self._olhar().isdigit():
            lexema += self._avancar()
        if self._olhar() == '.':
            # após '.', é obrigatório pelo menos um dígito
            proximo = self._olhar(1)
            if not (proximo.isascii() and proximo.isdigit()):
                raise ErroLexico(
                    "número mal formado: esperado dígito depois de '.'",
                    self.linha, self.coluna)
            lexema += self._avancar()
            while self._olhar().isascii() and self._olhar().isdigit():
                lexema += self._avancar()
        self.tokens.append(Token(NUM, lexema, linha, coluna))

    def _ler_identificador(self):
        linha, coluna = self.linha, self.coluna
        lexema = ''
        while self._eh_letra_ou_digito(self._olhar()):
            lexema += self._avancar()
        # palavra reservada só se o lexema inteiro for igual
        tipo = PALAVRAS_RESERVADAS.get(lexema, ID)
        self.tokens.append(Token(tipo, lexema, linha, coluna))

    @staticmethod
    def _eh_letra(c):
        return c != '' and c.isascii() and (c.isalpha() or c == '_')

    @staticmethod
    def _eh_letra_ou_digito(c):
        return c != '' and c.isascii() and (c.isalnum() or c == '_')

    def tokenizar(self):
        while self._olhar() != '':
            c = self._olhar()
            if c in ' \t\r\n':
                self._avancar()
            elif c == '/' and self._olhar(1) == '/':
                self._pular_comentario()
            elif c.isascii() and c.isdigit():
                self._ler_numero()
            elif self._eh_letra(c):
                self._ler_identificador()
            elif c in SIMBOLOS_COM_IGUAL:
                self._ler_operador_relacional()
            elif c in SIMBOLOS_SIMPLES:
                self.tokens.append(Token(c, c, self.linha, self.coluna))
                self._avancar()
            else:
                raise ErroLexico("caractere '%s' inesperado" % c,
                                 self.linha, self.coluna)
        self.tokens.append(Token(EOF, '', self.linha, self.coluna))
        return self.tokens

    def _ler_operador_relacional(self):
        linha, coluna = self.linha, self.coluna
        c = self._avancar()
        if self._olhar() == '=':
            c += self._avancar()
        elif c == '!':
            # '!' sozinho não é token da linguagem
            raise ErroLexico("caractere '!' inesperado", linha, coluna)
        self.tokens.append(Token(c, c, linha, coluna))
