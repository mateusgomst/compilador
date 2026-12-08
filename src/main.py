import sys

import interpretador
import semantico
from erros import ErroCompilacao
from lexer import Lexer
from parser import Parser, imprimir_ast


def main(argv):
    opcoes = [a for a in argv[1:] if a.startswith('--')]
    arquivos = [a for a in argv[1:] if not a.startswith('--')]
    desconhecidas = [o for o in opcoes if o not in ('--tokens', '--ast')]
    if len(arquivos) != 1 or desconhecidas:
        print("uso: main.py arquivo.txt [--tokens] [--ast]", file=sys.stderr)
        return 1
    try:
        with open(arquivos[0], encoding='utf-8') as f:
            texto = f.read()
    except OSError as e:
        print("Erro: não foi possível abrir '%s': %s" % (
            arquivos[0], e.strerror), file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print("Erro: '%s' não está em UTF-8" % arquivos[0], file=sys.stderr)
        return 1
    try:
        tokens = Lexer(texto).tokenizar()
        if '--tokens' in opcoes:
            for t in tokens:
                print("%d:%d  %s  %r" % (t.linha, t.coluna, t.tipo, t.lexema))
            return 0
        arvore = Parser(tokens).analisar()
        if '--ast' in opcoes:
            imprimir_ast(arvore)
            return 0
        semantico.analisar(arvore)
        interpretador.executar(arvore)
    except ErroCompilacao as e:
        sys.stdout.flush()  # mantém a ordem entre a saída e o erro
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
