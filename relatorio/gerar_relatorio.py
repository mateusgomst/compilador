# Gera relatorio.docx e converte para PDF (padrão ABNT / manual de TCC da PUC Goiás).
# Uso: ../.venv/bin/python gerar_relatorio.py
import os
import re
import subprocess

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "MiniCalc: interpretador de uma mini-linguagem imperativa"
AUTORES = ["Gabriel José", "Guilherme Candini", "Hugo Mourão", "Mateus Gomes Teixeira"]

doc = Document()
estilo = doc.styles['Normal']
estilo.font.name = 'Arial'
estilo.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
estilo.font.size = Pt(12)

sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.top_margin, sec.left_margin = Cm(3), Cm(3)
sec.bottom_margin, sec.right_margin = Cm(2), Cm(2)
sec.different_first_page_header_footer = True


def campo_pagina(par):
    run = par.add_run()
    for tipo, texto in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tipo:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), tipo)
        else:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = texto
        run._r.append(el)


cab = sec.header.paragraphs[0]
cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
campo_pagina(cab)


def formatar(par, espaco=1.5, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, recuo=True, depois=0, antes=0):
    f = par.paragraph_format
    f.line_spacing = espaco
    f.space_after, f.space_before = Pt(depois), Pt(antes)
    par.alignment = alinhamento
    if recuo:
        f.first_line_indent = Cm(1.25)


def texto(par, conteudo):
    # **negrito** e `código` dentro do texto (alternam ao encontrar a marca)
    negrito = codigo_ativo = False
    for parte in re.split(r'(\*\*|`)', conteudo):
        if parte == '**':
            negrito = not negrito
        elif parte == '`':
            codigo_ativo = not codigo_ativo
        elif parte:
            r = par.add_run(parte)
            r.bold = negrito
            if codigo_ativo:
                r.font.name = 'Courier New'
                r.font.size = Pt(10.5)


def paragrafo(conteudo):
    p = doc.add_paragraph()
    formatar(p)
    texto(p, conteudo)
    return p


def titulo(numero, conteudo):
    p = doc.add_paragraph()
    formatar(p, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, antes=6, depois=3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("%s %s" % (numero, conteudo.upper()))
    r.bold = True


def secao(numero, conteudo):
    p = doc.add_paragraph()
    formatar(p, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, antes=3, depois=0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("%s %s" % (numero, conteudo))
    r.bold = True


def legenda(conteudo):
    p = doc.add_paragraph()
    formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, antes=6, depois=3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(conteudo)
    r.font.size = Pt(10)


def fonte(conteudo="Autoria própria."):
    p = doc.add_paragraph()
    formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, antes=2, depois=8)
    r = p.add_run("Fonte: " + conteudo)
    r.font.size = Pt(10)


def codigo(linhas):
    # caixa com fonte monoespaçada, espaço simples
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cel = t.rows[0].cells[0]
    cel.paragraphs[0]._p.getparent().remove(cel.paragraphs[0]._p)
    for n, linha in enumerate(linhas):
        p = cel.add_paragraph()
        formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False)
        p.paragraph_format.keep_with_next = n < len(linhas) - 1
        r = p.add_run(linha)
        r.font.name = 'Courier New'
        r._r.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
        r.font.size = Pt(9)
    sp = doc.add_paragraph()
    formatar(sp, espaco=1.0, recuo=False)
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = Pt(3)


def tabela(cabecalho, linhas, larguras):
    t = doc.add_table(rows=1, cols=len(cabecalho))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, c in enumerate(cabecalho):
        cel = t.rows[0].cells[i]
        cel.text = ''
        r = cel.paragraphs[0].add_run(c)
        r.bold = True
        r.font.size = Pt(10)
    for linha in linhas:
        cels = t.add_row().cells
        for i, c in enumerate(linha):
            cels[i].text = ''
            texto(cels[i].paragraphs[0], c)
            for r in cels[i].paragraphs[0].runs:
                r.font.size = Pt(10) if r.font.name != 'Courier New' else Pt(9.5)
    t.autofit = False
    for i, w in enumerate(larguras):
        t.columns[i].width = Cm(w)
    for row in t.rows:
        for i, w in enumerate(larguras):
            row.cells[i].width = Cm(w)
        for cel in row.cells:
            for p in cel.paragraphs:
                formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False)
    return t


# ---------------------------------------------------------------- capa
def linha_capa(conteudo, negrito=False, antes=0):
    p = doc.add_paragraph()
    formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, antes=antes)
    r = p.add_run(conteudo)
    r.bold = negrito


linha_capa("PONTIFÍCIA UNIVERSIDADE CATÓLICA DE GOIÁS")
linha_capa("ESCOLA POLITÉCNICA E DE ARTES")
linha_capa("GRADUAÇÃO EM CIÊNCIA DA COMPUTAÇÃO")
lp = doc.add_paragraph()
formatar(lp, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, antes=40)
lp.add_run().add_picture(os.path.join(AQUI, 'logo_puc.jpg'), height=Cm(4.5))
linha_capa(TITULO.upper(), negrito=True, antes=150)
linha_capa("Relatório técnico da AED de Compiladores (CIC8011)", antes=14)
for i, a in enumerate(AUTORES):
    linha_capa(a.upper(), antes=70 if i == 0 else 0)
linha_capa("GOIÂNIA", antes=70)
linha_capa("2026")

doc.add_page_break()

# ---------------------------------------------------------------- texto
titulo("1", "Introdução")
paragrafo("A MiniCalc é uma linguagem imperativa pequena que definimos para esta AED. Ela tem variáveis numéricas, "
          "`print`, `if/else` e `while`. O programa que construímos lê um arquivo `.txt` escrito nessa linguagem, "
          "faz as análises léxica, sintática e semântica e depois executa, imprimindo o resultado. Se houver erro, "
          "ele mostra uma mensagem com linha e coluna e para no primeiro erro. A implementação é um interpretador "
          "em Python 3, só com a biblioteca padrão, com cerca de 640 linhas.")

titulo("2", "A linguagem")
paragrafo("Um programa é uma sequência de comandos: atribuição `x = expr;`, `print(expr);`, "
          "`if (cond) { ... }` com `else { ... }` opcional e `while (cond) { ... }`. As chaves são obrigatórias. "
          "Os operadores são `+ - * /`, menos unário e parênteses. As comparações `< > <= >= == !=` só aparecem "
          "dentro de `if` e `while`. Os números são inteiros ou decimais e um valor sem parte fracionária sai sem "
          "`.0` (`6 / 3` imprime `2`). Comentários começam com `//` e vão até o fim da linha.")
legenda("Quadro 1 – Programa de exemplo e a saída")
codigo(["// soma de 1 a 5                  Saída:",
        "soma = 0;                        15",
        "i = 1;                           1",
        "while (i <= 5) {",
        "    soma = soma + i;",
        "    i = i + 1;",
        "}",
        "print(soma);",
        "if (soma > 10) { print(1); } else { print(0); }"])
fonte("exemplos/validos/soma.txt.")

titulo("3", "Arquitetura")
paragrafo("O interpretador é um fluxo de quatro fases, e cada uma só roda se a anterior não deu erro (Figura 1). "
          "O `main.py` captura qualquer `ErroCompilacao`, imprime em stderr e sai com código 1.")
legenda("Figura 1 – Fluxo das fases")
t = doc.add_table(rows=1, cols=7)
t.style = 'Table Grid'
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for cel, conteudo in zip(t.rows[0].cells, ["texto", "Lexer", "tokens", "Parser", "AST", "Semântico", "Interpretador"]):
    cel.text = ''
    p = cel.paragraphs[0]
    formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False)
    r = p.add_run(conteudo)
    r.font.size = Pt(8.5)
    r.bold = conteudo in ("Lexer", "Parser", "Semântico", "Interpretador")
for i, cel in enumerate(t.rows[0].cells):
    cel.width = Cm(3.2 if i == 6 else 2.0)
fonte()
paragrafo("Os arquivos de `src/` são `tokens.py` (classe `Token`), `erros.py` (um erro por fase, com linha e coluna), "
          "`lexer.py`, `ast_nodes.py` (dez nós), `parser.py`, `semantico.py`, `interpretador.py` e `main.py`, "
          "com as opções `--tokens` e `--ast`.")

titulo("4", "Análise léxica")
paragrafo("O lexer é escrito à mão, caractere por caractere, sem expressões regulares. Há 23 tipos de token: "
          "4 palavras reservadas, `ID`, `NUM`, `EOF`, 4 operadores aritméticos, 6 relacionais, `=` e 5 delimitadores. "
          "Cada token guarda tipo, lexema, linha e coluna, e a coluna volta a 1 a cada quebra de linha. "
          "O Quadro 2 resume o autômato.")
legenda("Quadro 2 – Estados do autômato do lexer")
tabela(["Estado", "Entrada", "Próximo estado"], [
    ["inicial", "letra ou `_`", "ID: segue com letra, dígito ou `_`; no fim consulta a tabela de reservadas"],
    ["inicial", "dígito", "INT: segue com dígitos; com `.` vai para PONTO"],
    ["PONTO", "dígito", "DEC (aceita). Outro caractere: erro léxico (rejeita `3.`)"],
    ["inicial", "`< > = !`", "olha o próximo; se for `=`, token de dois caracteres. `!` sem `=`: erro"],
    ["inicial", "`//`", "comentário: consome até o `\\n`"],
], [2.2, 3.0, 10.8])
fonte()
paragrafo("`<=` exige lookahead de 1 porque, ao ler `<`, ainda não se sabe se o token é `<` ou `<=`. "
          "`while` é reservada e `whilex` é identificador porque a consulta à tabela usa o lexema inteiro, "
          "depois de ler o identificador até o fim.")

titulo("5", "Gramática e análise sintática")
paragrafo("A gramática completa, com FIRST, FOLLOW e a prova LL(1), está em `gramatica.md`. A precedência vem "
          "dos níveis `expr` (`+ -`), `termo` (`* /`) e `fator` (número, variável, parênteses, menos unário). "
          "Por isso `2 + 3 * 4` dá 14: o `3 * 4` é um único `termo` dentro da soma. A forma natural "
          "`expr → expr '+' termo` tem recursão à esquerda, e num parser descendente `expr()` chamaria `expr()` "
          "sem consumir token. Seguindo Aho et al. (2008), trocamos por `expr → termo expr_linha` e "
          "`expr_linha → '+' termo expr_linha | '-' termo expr_linha | ε`, e o mesmo para `termo`.")
paragrafo("Recalculamos FIRST e FOLLOW por ponto fixo com um script, e o resultado bateu com a tabela de partida. "
          "O único não terminal com ε que pede atenção é `senao`: `else` está em FIRST(senao) e não está em "
          "FOLLOW(senao), então a escolha depende só do token atual e a gramática é LL(1) (LOUDEN, 2004).")
paragrafo("O parser é descendente recursivo preditivo, com um método por não terminal e o mesmo nome da gramática. "
          "`consumir(tipo)` avança se o token bate e, se não, lança `ErroSintatico` com o esperado e o encontrado. "
          "`expr_linha` e `termo_linha` acumulam o `BinOp` à esquerda, então `10 - 4 - 3` vira `(10 - 4) - 3 = 3`. "
          "O Quadro 3 mostra a AST de `x = 2 + 3 * 4; print(x);`.")
legenda("Quadro 3 – Saída de `--ast` para exemplos/validos/curto.txt")
codigo(["Programa", "  Atribuicao x", "    BinOp +", "      Num 2", "      BinOp *",
        "        Num 3", "        Num 4", "  Print", "    Var x"])
fonte()

titulo("6", "Semântica e execução")
paragrafo("Há duas tabelas de símbolos. A do semântico é um conjunto com os nomes que já apareceram à esquerda de "
          "uma atribuição, na ordem do texto, mesmo dentro de `if` ou `while`. Em `x = x + 1;` sem `x` antes, a "
          "expressão é verificada antes de o nome ser marcado como definido, então o `x` da direita é erro. "
          "A do interpretador é um dicionário `nome → valor`. A divisão por zero tem duas formas: `x / 0` com zero "
          "literal é erro semântico, pego antes de executar, e `a / b` com `b` valendo zero só aparece na execução "
          "e é erro de execução na posição do `/`.")

titulo("7", "Decisões de implementação")
paragrafo("Escolhemos um interpretador, e não um gerador de código, para concentrar o esforço nas fases de análise. "
          "O programa para no primeiro erro, sem modo pânico, o que dá uma mensagem por programa inválido e testes "
          "simples. A checagem semântica segue a ordem do texto, e não o caminho de execução, o que tem uma "
          "consequência mostrada na seção 9. A linguagem é pequena de propósito, sem funções, vetores ou tipos.")

titulo("8", "Exemplos de execução")
paragrafo("Os onze exemplos de `exemplos/` têm saída esperada em `.esperado`, e `python3 testes/run_tests.py` "
          "termina com `11/11 OK`. O Quadro 4 mostra um exemplo de cada erro.")
legenda("Quadro 4 – Mensagens de erro dos exemplos inválidos")
codigo(["erro_lexico.txt (linha 2: y = 2 @ 3;)",
        "Erro léxico [linha 2, coluna 7]: caractere '@' inesperado",
        "",
        "erro_sintatico_ponto_virgula.txt (linha 1: x = 1, sem ';')",
        "Erro sintático [linha 2, coluna 1]: esperado ';', encontrado 'print'",
        "",
        "erro_semantico.txt (linha 2: z = w + 1;)",
        "Erro semântico [linha 2, coluna 5]: variável 'w' usada antes de receber valor",
        "",
        "erro_execucao.txt (a = 10; b = 0; print(a / b);)",
        "Erro de execução [linha 3, coluna 9]: divisão por zero"])
fonte()

titulo("9", "Dificuldades e aprendizados")
paragrafo("Registramos cada problema real no momento em que apareceu. Foram três, todos achados em revisão do código "
          "antes de cada commit, e nenhum dos onze exemplos os cobria.")
paragrafo("**Arquivo fora de UTF-8 (`main.py`).** Um arquivo com o byte `\\xff` encerrava o programa com traceback de "
          "`UnicodeDecodeError`, porque `main` só tratava `OSError` no `open`. Acrescentamos um "
          "`except UnicodeDecodeError` que imprime uma mensagem e sai com 1.")
paragrafo("**Expressão longa (`parser.py`).** Com `x = 1 + 1 + ... + 1;` de 600 termos, o programa dava "
          "`RecursionError`, porque `expr_linha` e `termo_linha` chamavam a si mesmas a cada operador, como na "
          "gramática. Trocamos a recursão final por um `while` que atualiza o `BinOp` acumulado. Com 5000 termos "
          "funciona e a associatividade à esquerda continua igual.")
paragrafo("**Variável definida só dentro de um `if` (`interpretador.py`).** Em "
          "`if (1 > 2) { y = 1; } print(y);` o semântico aceita, pois a atribuição aparece antes no texto, e o "
          "interpretador lia `self.variaveis['y']` e dava `KeyError: 'y'`. Agora `avaliar` confere o nome e lança "
          "`Erro de execução [linha 1, coluna 29]: variável 'y' usada antes de receber valor`. Aprendemos que a "
          "checagem estática pela ordem do texto não cobre tudo e que os exemplos precisam incluir casos de borda "
          "(arquivo vazio, `3.`, `!` sozinho, `else` sem `if`).")
paragrafo("Usamos um assistente de IA para gerar o código e rascunhar este relatório a partir dos fatos do projeto "
          "(código, saídas reais e o registro de ocorrências). Conferimos os exemplos e os números contra o código "
          "entregue.")

p = doc.add_paragraph()
formatar(p, espaco=1.5, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, antes=12)
r = p.add_run("REFERÊNCIAS")
r.bold = True
for ref in ["AHO, Alfred V. et al. **Compiladores**: princípios, técnicas e ferramentas. 2. ed. São Paulo: Pearson Education Brasil, 2008.",
            "LOUDEN, Kenneth C. **Compiladores**: princípios e práticas. São Paulo: Cengage Learning, 2004."]:
    p = doc.add_paragraph()
    formatar(p, espaco=1.0, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, depois=8)
    texto(p, ref)

saida = os.path.join(AQUI, 'relatorio.docx')
doc.save(saida)
subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', AQUI, saida],
               check=True, capture_output=True)
os.remove(saida)
