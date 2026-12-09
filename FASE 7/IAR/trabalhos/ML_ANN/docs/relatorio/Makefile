# make        compila o relatorio.pdf (precisa de pdflatex, bibtex e latexmk)
# make dados  regenera figuras/ e tabelas/ a partir dos notebooks e de ../../testes/*.csv (não treina nada)
# make clean  remove os arquivos auxiliares do LaTeX
PY := ../../.venv/bin/python

relatorio.pdf: relatorio.tex refs.bib $(wildcard tabelas/*.tex figuras/*.png)
	latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex

dados:
	$(PY) gerar_figuras.py

clean:
	latexmk -c
	rm -f relatorio.bbl
