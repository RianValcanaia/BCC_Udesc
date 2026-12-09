# make        compila o relatorio.pdf (pdflatex, bibtex e latexmk)
# make clean  remove os arquivos auxiliares do LaTeX
# as figuras e tabelas são cópias de ../relatorio (geradas lá por gerar_figuras.py)
relatorio.pdf: relatorio.tex refs.bib $(wildcard tabelas/*.tex figuras/*.png)
	latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex

clean:
	latexmk -c
	rm -f relatorio.bbl
