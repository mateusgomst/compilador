import difflib
import os
import subprocess
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
MAIN = os.path.join(RAIZ, 'src', 'main.py')
EXEMPLOS = os.path.join(RAIZ, 'exemplos')


def listar_exemplos():
    achados = []
    for pasta, _, arquivos in os.walk(EXEMPLOS):
        for nome in arquivos:
            caminho = os.path.join(pasta, nome)
            if nome.endswith('.txt') and os.path.exists(caminho[:-4] + '.esperado'):
                achados.append(caminho)
    return sorted(achados)


def main():
    exemplos = listar_exemplos()
    ok = 0
    for caminho in exemplos:
        nome = os.path.relpath(caminho, EXEMPLOS)
        with open(caminho[:-4] + '.esperado', encoding='utf-8') as f:
            esperado = f.read()
        r = subprocess.run([sys.executable, MAIN, caminho],
                           capture_output=True, text=True, encoding='utf-8')
        obtido = r.stdout + r.stderr
        if obtido == esperado:
            ok += 1
            print('OK     ' + nome)
        else:
            print('FALHOU ' + nome)
            diff = difflib.unified_diff(
                esperado.splitlines(), obtido.splitlines(),
                'esperado', 'obtido', lineterm='')
            for linha in diff:
                print('    ' + linha)
    print('%d/%d OK' % (ok, len(exemplos)))
    return 0 if ok == len(exemplos) else 1


if __name__ == '__main__':
    sys.exit(main())
