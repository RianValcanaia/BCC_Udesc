"""Gera as figuras e tabelas do relatório a partir dos notebooks e dos CSVs de ../../testes.

uso: ../../.venv/bin/python gerar_figuras.py      (a partir da pasta docs/relatorio/)

Não treina nenhuma rede: só lê o que já foi salvo.

Saídas:
  figuras/r15_*.png, figuras/bin_*.png   imagens copiadas das saídas salvas em r15.ipynb e binario.ipynb
  figuras/bin_seeds.png                  val_acc das 10 seeds de cada configuração (confirmação final e desempate)
  figuras/bin_grade2.png                 val_acc média das 18 arquiteturas da grade 2, por learning rate
  tabelas/*.tex                          tabelas incluídas pelo relatorio.tex
"""
import ast
import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

AQUI = Path(__file__).parent
RAIZ = AQUI.parent.parent  # ML_ANN/
TESTES = RAIZ / "testes"
FIG = AQUI / "figuras"
TAB = AQUI / "tabelas"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)

AZUL, LARANJA, CINZA = "#2a78d6", "#eb6834", "#8a8984"
TINTA, TINTA2 = "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA, "text.color": TINTA,
                     "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.spines.top": False,
                     "axes.spines.right": False})


def br(x, casas=3):
    """número com vírgula decimal"""
    return f"{x:.{casas}f}".replace(".", ",")


def rede(s):
    """'(8, 4)' -> '(8,\\,4)'"""
    return "(" + ",\\,".join(str(n) for n in ast.literal_eval(s)) + ")"


# ------------------------------------------------------------------ imagens dos notebooks
# (notebook, trecho do código da célula, índice da imagem na célula, arquivo de saída)
IMAGENS = [
    ("r15.ipynb", 'title="R15 por classe"', 1, "r15_dispersao.png"),
    ("r15.ipynb", "plotar_curvas(historico_final", 0, "r15_curvas.png"),
    ("r15.ipynb", "Fronteira de decisão do modelo final", 0, "r15_fronteira.png"),
    ("binario.ipynb", "binario[NUMERICAS].hist(", 0, "bin_histogramas.png"),
    ("binario.ipynb", 'ax.set_title("Matriz de correlação")', 0, "bin_correlacao.png"),
    ("binario.ipynb", "treinar_curvas(MELHOR_CONFIG)\nmelhor_epoca", 0, "bin_curvas.png"),
    ("binario.ipynb", "ConfusionMatrixDisplay.from_predictions(y_test_np, (prob_test", 0, "bin_confusao.png"),
    ("binario.ipynb", 'ax.set_title("Curva ROC do modelo final")', 0, "bin_roc.png"),
]


def extrair_imagens():
    for nb, trecho, k, saida in IMAGENS:
        celulas = json.loads((RAIZ / nb).read_text())["cells"]
        achou = False
        for c in celulas:
            if c["cell_type"] != "code" or trecho not in "".join(c["source"]):
                continue
            pngs = [o["data"]["image/png"] for o in c.get("outputs", []) if "image/png" in o.get("data", {})]
            if len(pngs) > k:
                (FIG / saida).write_bytes(base64.b64decode(pngs[k]))
                achou = True
            break
        print(("ok    " if achou else "FALTA ") + saida + ("" if achou else f"  (rode a célula de {nb} que contém {trecho!r})"))


# ------------------------------------------------------------------ tabelas
def escrever(nome, linhas):
    (TAB / nome).write_text("\n".join(linhas) + "\n")
    print("ok    tabelas/" + nome)


def resumo(df, chave):
    return df.groupby(chave, sort=False).agg(
        acc=("val_acc", "mean"), sd=("val_acc", "std"), mn=("val_acc", "min"), mx=("val_acc", "max"),
        loss=("val_loss", "mean"), tr=("train_acc", "mean"), ep=("epocas_rodadas", "mean"),
        par=("parametros", "first"), n=("val_acc", "size"))


def tabela_confirmacao1():
    df = pd.read_csv(TESTES / "resultados_confirmacao_binario.csv")
    nomes = {"atual": "Mediana", "iterativa": "Iterativa (regressão)",
             "iterativa_arvores": "Iterativa com árvores", "knn": "KNN ($k=5$)"}
    r = resumo(df, ["variante", "neuronios"]).sort_values("acc").reset_index()
    ln = [r"\begin{tabular}{@{}llrccc@{}}", r"\hline",
          r"\textbf{Imputação} & \textbf{Rede} & \textbf{Parâm.} & \textbf{Acurácia val.} & \textbf{Pior / melhor} & \textbf{Perda val.}\\",
          r"\hline"]
    for _, x in r.iterrows():
        ln.append(f"{nomes[x.variante]} & {rede(x.neuronios)} & {x.par} & {br(x.acc)} $\\pm$ {br(x.sd)} & "
                  f"{br(x.mn)} / {br(x.mx)} & {br(x.loss)}\\\\")
    ln += [r"\hline", r"\end{tabular}"]
    escrever("confirmacao1.tex", ln)


def tabela_grade2():
    df = pd.read_csv(TESTES / "resultados_grade2_binario.csv")
    r = resumo(df, ["neuronios", "lr"]).sort_values(["acc", "loss"], ascending=[False, True]).reset_index()
    ln = [r"\begin{tabular}{@{}lcrcccc@{}}", r"\hline",
          r"\textbf{Rede} & \textbf{lr} & \textbf{Parâm.} & \textbf{Acurácia val.} & \textbf{Pior / melhor} & \textbf{Perda val.} & \textbf{Épocas}\\",
          r"\hline"]
    linhas = list(r.head(8).iterrows()) + [None] + list(r.tail(3).iterrows())
    for item in linhas:
        if item is None:
            ln.append(r"\multicolumn{7}{c}{$\vdots$}\\")
            continue
        _, x = item
        ln.append(f"{rede(x.neuronios)} & {br(x.lr, 3)} & {x.par} & {br(x.acc)} & {br(x.mn)} / {br(x.mx)} & "
                  f"{br(x.loss)} & {x.ep:.0f}\\\\")
    ln += [r"\hline", r"\end{tabular}"]
    escrever("grade2.tex", ln)


NOMES_FINAL = {
    "grade2 #1": r"(8,\,4), lr 0,01, batch 64, RLROP",
    "grade2 #1 com batch 32": r"(8,\,4), lr 0,01, batch 32, RLROP",
    "grade2 #3": r"(8,\,8,\,8), lr 0,001, batch 64, RLROP",
    "grade2 #1 com Adam": r"(8,\,4), lr 0,01, batch 64, RLROP, Adam",
    "referencia (8, 8, 8)": r"(8,\,8,\,8), lr 0,01, batch 32",
    "grade2 #2": r"(16,\,16), lr 0,01, batch 64, RLROP",
}


def tabela_confirmacao_final():
    df = pd.read_csv(TESTES / "resultados_confirmacao_final_binario.csv")
    r = resumo(df, "nome").sort_values("acc", ascending=False)
    ln = [r"\begin{tabular}{@{}lrccc@{}}", r"\hline",
          r"\textbf{Configuração} & \textbf{Parâm.} & \textbf{Acurácia val.} & \textbf{Pior / melhor} & \textbf{Perda val.}\\",
          r"\hline"]
    for nome, x in r.iterrows():
        ln.append(f"{NOMES_FINAL[nome]} & {int(x.par)} & {br(x.acc)} $\\pm$ {br(x.sd)} & {br(x.mn)} / {br(x.mx)} & "
                  f"{br(x.loss)}\\\\")
    ln += [r"\hline", r"\end{tabular}"]
    escrever("confirmacao_final.tex", ln)


def tabela_teste():
    df = pd.read_csv(TESTES / "resultados_teste_seeds_binario.csv")
    nomes = [("val_acc", "Acurácia na validação"), ("acuracia", "Acurácia"), ("precisao", "Precisão"),
             ("sensibilidade", "Sensibilidade (recall)"), ("especificidade", "Especificidade"),
             ("vpn", "Valor preditivo negativo"), ("f1", "F1"), ("auc", "AUC")]
    ln = [r"\begin{tabular}{@{}lccc@{}}", r"\hline",
          r"\textbf{Métrica} & \textbf{Média $\pm$ desvio} & \textbf{Mínimo} & \textbf{Máximo}\\", r"\hline"]
    for col, rot in nomes:
        s = df[col]
        ln.append(f"{rot} & {br(s.mean())} $\\pm$ {br(s.std())} & {br(s.min())} & {br(s.max())}\\\\")
        if col == "val_acc":
            ln.append(r"\hline")
    ln += [r"\hline", r"\end{tabular}"]
    escrever("teste_seeds.tex", ln)


# ------------------------------------------------------------------ figuras novas
def figura_seeds():
    cf = pd.read_csv(TESTES / "resultados_confirmacao_final_binario.csv")
    de = pd.read_csv(TESTES / "resultados_desempate_binario.csv")
    ordem = cf.groupby("nome").val_acc.mean().sort_values().index.tolist()
    rot_cf = {k: v.replace(r"\,", " ").replace(", RLROP", " + RLROP") for k, v in NOMES_FINAL.items()}
    rot_de = {"(8, 4) batch 64 + ReduceLROnPlateau": "(8, 4), batch 64 + RLROP",
              "(8, 8, 8, 8) batch 32": "(8, 8, 8, 8), batch 32"}

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.6), height_ratios=[6, 2.4], sharex=True)
    for ax, df, chaves, rot in [(a1, cf, ordem, rot_cf), (a2, de, ["(8, 8, 8, 8) batch 32",
                                "(8, 4) batch 64 + ReduceLROnPlateau"], rot_de)]:
        col = "nome" if "nome" in df else "config"
        for i, k in enumerate(chaves):
            v = df[df[col] == k].val_acc.to_numpy()
            destaque = k.startswith("grade2 #1") and k == "grade2 #1" or k.startswith("(8, 4)")
            cor = AZUL if destaque else CINZA
            jit = np.random.default_rng(i).uniform(-0.12, 0.12, len(v))
            ax.scatter(v, i + jit, s=14, color=cor, alpha=0.75, linewidths=0)
            ax.plot([v.mean()] * 2, [i - 0.3, i + 0.3], color=LARANJA if destaque else TINTA2, lw=2)
        ax.set_yticks(range(len(chaves)))
        ax.set_yticklabels([rot[k] for k in chaves])
        ax.grid(axis="x", color="#e5e4de", lw=0.6)
    a1.set_title("Confirmação final (seeds 3000–3009)", loc="left", fontsize=9)
    a2.set_title("Desempate (10 seeds sorteadas)", loc="left", fontsize=9)
    a2.set_xlabel("Acurácia de validação (pontos: seeds; traço: média)")
    fig.tight_layout()
    fig.savefig(FIG / "bin_seeds.png", dpi=200)
    plt.close(fig)
    print("ok    figuras/bin_seeds.png")


def figura_grade2():
    """uma linha por arquitetura; em cada linha, um ponto por learning rate (média das 3 sementes)
    e uma barra da pior à melhor semente"""
    df = pd.read_csv(TESTES / "resultados_grade2_binario.csv")
    df["rede"] = df.neuronios.map(lambda s: ast.literal_eval(s))
    arqs = sorted(df.rede.unique(), key=lambda a: (len(a), a))
    pos = {a: len(arqs) - 1 - i for i, a in enumerate(arqs)}           # primeira arquitetura no topo
    fig, ax = plt.subplots(figsize=(6.4, 6.2))
    for i, a in enumerate(arqs):                                        # faixas alternadas por arquitetura
        if i % 2 == 0:
            ax.axhspan(pos[a] - 0.5, pos[a] + 0.5, color="#f1f0ea", zorder=0)
    for lr, cor, d in [(0.01, AZUL, 0.15), (0.001, LARANJA, -0.15)]:
        g = df[df.lr == lr].groupby("rede").val_acc
        y = [pos[a] + d for a in arqs]
        m = [g.mean()[a] for a in arqs]
        ax.hlines(y, [g.min()[a] for a in arqs], [g.max()[a] for a in arqs], color=cor, lw=1.4, zorder=2)
        ax.scatter(m, y, color=cor, s=26, zorder=3, label=f"lr = {str(lr).replace('.', ',')}")
    ax.set_yticks([pos[a] for a in arqs])
    ax.set_yticklabels(["(" + ", ".join(map(str, a)) + ")" for a in arqs], fontsize=8)
    ax.set_ylim(-0.5, len(arqs) - 0.5)
    for k, n in enumerate((2, 3, 4)):                                   # separa e rotula 2, 3 e 4 camadas
        ys = [pos[a] for a in arqs if len(a) == n]
        if k:
            ax.axhline(max(ys) + 0.5, color=CINZA, lw=0.8)
        ax.text(1.01, np.mean(ys), f"{n} camadas", transform=ax.get_yaxis_transform(), va="center",
                fontsize=8, color=TINTA2, rotation=270)
    ax.set_xlabel("Acurácia de validação (ponto: média das 3 sementes; barra: pior a melhor semente)")
    ax.grid(axis="x", color="#e5e4de", lw=0.6)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.06))
    fig.tight_layout()
    fig.savefig(FIG / "bin_grade2.png", dpi=200)
    plt.close(fig)
    print("ok    figuras/bin_grade2.png")


def figura_ativacoes():
    """as quatro funções de ativação apresentadas em aula"""
    z = np.linspace(-4, 4, 400)
    funcoes = [("Linear: $f(z)=z$", z), ("Sigmoide: $\\sigma(z)=1/(1+e^{-z})$", 1 / (1 + np.exp(-z))),
               ("Tanh: $\\tanh(z)$", np.tanh(z)), ("ReLU: $\\max(0,z)$", np.maximum(0, z))]
    fig, axes = plt.subplots(1, 4, figsize=(8.6, 2.1))
    for ax, (titulo, y) in zip(axes, funcoes):
        ax.axhline(0, color="#d5d4cc", lw=0.7)
        ax.axvline(0, color="#d5d4cc", lw=0.7)
        ax.plot(z, y, color=AZUL, lw=1.8)
        ax.set_title(titulo, fontsize=8)
        ax.set_xlabel("$z$")
        ax.set_ylim(-1.3, 4.2 if "ReLU" in titulo or "Linear" in titulo else 1.3)
        if "Linear" in titulo:
            ax.set_ylim(-4.2, 4.2)
    fig.tight_layout()
    fig.savefig(FIG / "ativacoes.png", dpi=200)
    plt.close(fig)
    print("ok    figuras/ativacoes.png")


def figura_rede(camadas, entradas, saidas, titulos, arquivo):
    """desenha a MLP final: um círculo por neurônio e todas as ligações entre camadas vizinhas"""
    altura = max(camadas)
    fig, ax = plt.subplots(figsize=(1.9 * len(camadas) + 2.2, 0.36 * altura + 1.2))
    xs = np.arange(len(camadas)) * 1.6
    pos = []
    for x, n in zip(xs, camadas):
        ys = (np.arange(n) - (n - 1) / 2)[::-1]  # centralizado, de cima para baixo
        pos.append([(x, y) for y in ys])
    for a, b in zip(pos[:-1], pos[1:]):
        for x1, y1 in a:
            for x2, y2 in b:
                ax.plot([x1, x2], [y1, y2], color="#b9b8b0", lw=0.45, zorder=1)
    for i, camada in enumerate(pos):
        cor = AZUL if i == 0 else (LARANJA if i == len(pos) - 1 else "#5b9be0")
        for x, y in camada:
            ax.scatter(x, y, s=150, color=cor, edgecolor=TINTA2, linewidths=0.6, zorder=3)
        ax.text(xs[i], altura / 2 + 0.6, titulos[i], ha="center", va="bottom", fontsize=8.5, color=TINTA)
    for (x, y), nome in zip(pos[0], entradas):
        ax.text(x - 0.22, y, nome, ha="right", va="center", fontsize=7.5, color=TINTA2)
    for (x, y), nome in zip(pos[-1], saidas):
        ax.text(x + 0.22, y, nome, ha="left", va="center", fontsize=7.5, color=TINTA2)
    pesos = sum(a * b + b for a, b in zip(camadas[:-1], camadas[1:]))
    ax.text(xs.mean(), -altura / 2 - 0.5, f"{' → '.join(map(str, camadas))}   ({pesos} parâmetros)",
            ha="center", va="top", fontsize=8.5, color=TINTA)
    ax.set_xlim(xs[0] - 1.6, xs[-1] + 1.4)
    ax.set_ylim(-altura / 2 - 1.2, altura / 2 + 1.5)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(FIG / arquivo, dpi=200)
    plt.close(fig)
    print("ok    figuras/" + arquivo)


if __name__ == "__main__":
    extrair_imagens()
    tabela_confirmacao1()
    tabela_grade2()
    tabela_confirmacao_final()
    tabela_teste()
    figura_seeds()
    figura_grade2()
    figura_ativacoes()
    figura_rede([2, 6, 15], ["x1", "x2"], [f"classe {k}" for k in range(1, 16)],
                ["Entrada\n2", "Oculta\n6 · ReLU", "Saída\n15 · softmax"], "r15_rede.png")
    figura_rede([14, 8, 4, 1],
                ["sensor_a", "sensor_b", "sensor_c", "measurement_d", "measurement_e", "measurement_f",
                 "measurement_g", "measurement_h", "measurement_i", "ratio_j", "env = cold", "env = hot",
                 "env = mild", "env = unknown"],
                ["P(target = 1)"],
                ["Entrada\n14", "Oculta 1\n8 · ReLU", "Oculta 2\n4 · ReLU", "Saída\n1 · sigmoide"],
                "bin_rede.png")
