# Relatório ML_ANN

- `relatorio.tex`, `refs.bib`, `sbc-template.sty`, `sbc.bst`, `caption2.sty`: projeto LaTeX (modelo SBC).
- `relatorio.pdf`: versão compilada.
- `gerar_figuras.py`: gera `figuras/` e `tabelas/` sem treinar nenhuma rede:
  - copia as imagens salvas nas saídas de `../../r15.ipynb` e `../../binario.ipynb`
    (dispersão, curvas, fronteira, histogramas, correlação, matriz de confusão e ROC);
  - monta as tabelas e as figuras da busca de hiperparâmetros a partir de `../../testes/*.csv`.

As imagens vêm da última execução salva de cada notebook. Como a semente da divisão é sorteada a cada
execução, rodar o notebook de novo muda essas figuras; depois disso, rode `make dados` e confira os números
do texto que citam a execução única (seções de validação e avaliação final da base binária).

## Fluxo

```bash
make dados    # figuras e tabelas
make          # compila o relatorio.pdf
```
