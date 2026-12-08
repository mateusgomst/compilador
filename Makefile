PYTHON  ?= python3
NOME    := minicalc
ENTREGA := dist/entrega
ZIP     := dist/$(NOME)-entrega.zip
VENV    := .venv

.PHONY: help run tokens ast test binario entrega clean

help:
	@echo "make run ARQ=exemplos/validos/soma.txt   executa um programa"
	@echo "make tokens ARQ=...                       mostra os tokens"
	@echo "make ast ARQ=...                          mostra a AST"
	@echo "make test                                 roda os testes"
	@echo "make binario                              gera dist/$(NOME)"
	@echo "make entrega                              gera $(ZIP)"
	@echo "make clean                                apaga dist/ e build/"

run:
	$(PYTHON) src/main.py $(ARQ)

tokens:
	$(PYTHON) src/main.py $(ARQ) --tokens

ast:
	$(PYTHON) src/main.py $(ARQ) --ast

test:
	$(PYTHON) testes/run_tests.py

$(VENV)/bin/pyinstaller:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install -q pyinstaller

binario: $(VENV)/bin/pyinstaller
	$(VENV)/bin/pyinstaller --onefile --clean --log-level WARN \
		--name $(NOME) --paths src --distpath dist --workpath build/pyi --specpath build src/main.py

# Entrega: só o que está nesta lista entra no zip.
# Entregáveis obrigatórios: código-fonte, gramática e relatório.
# O binário entra se já tiver sido gerado com `make binario`.
OBRIGATORIOS := src/main.py gramatica.md README.md

entrega:
	@for f in $(OBRIGATORIOS); do [ -f $$f ] || { echo "Falta $$f"; exit 1; }; done
	@ls relatorio/*.pdf >/dev/null 2>&1 || { echo "Falta o relatório em PDF em relatorio/"; exit 1; }
	rm -rf $(ENTREGA) $(ZIP)
	mkdir -p $(ENTREGA)/src $(ENTREGA)/relatorio
	cp src/*.py $(ENTREGA)/src/
	cp -r exemplos testes $(ENTREGA)/
	cp gramatica.md README.md $(ENTREGA)/
	cp relatorio/*.pdf $(ENTREGA)/relatorio/
	[ ! -f dist/$(NOME) ] || cp dist/$(NOME) $(ENTREGA)/
	find $(ENTREGA) \( -name '__pycache__' -o -name '.gitkeep' -o -name '*.pyc' \) -prune -exec rm -rf {} +
	cd $(ENTREGA) && zip -qr ../$(NOME)-entrega.zip .
	@echo "Conteúdo de $(ZIP):"
	@unzip -l $(ZIP) | awk 'NR>3 {print "  " $$4}' | sed '/^  $$/d'

clean:
	rm -rf dist build
	find . -name '__pycache__' -prune -exec rm -rf {} +
