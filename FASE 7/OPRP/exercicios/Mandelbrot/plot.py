import csv
import sys
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as ticker
from collections import defaultdict
import statistics

DIR      = os.path.dirname(__file__)
CSV_FILE = os.path.join(DIR, "results_raw.csv")
OUT_DIR  = os.path.join(DIR, "graficos")
os.makedirs(OUT_DIR, exist_ok=True)

data = defaultdict(list)

try:
    with open(CSV_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row["threads"].strip():
                continue
            t = int(row["threads"])
            s = float(row["real_s"].replace(",", "."))
            data[t].append(s)
except FileNotFoundError:
    print(f"Arquivo não encontrado: {CSV_FILE}")
    sys.exit(1)

if not data:
    print("CSV vazio ou sem dados válidos.")
    sys.exit(1)

threads_list = sorted(data.keys())
means        = [statistics.mean(data[t])   for t in threads_list]
medians      = [statistics.median(data[t]) for t in threads_list]
boxes        = [data[t]                    for t in threads_list]

mins          = [min(data[t]) for t in threads_list]
maxs          = [max(data[t]) for t in threads_list]

t1_mean       = means[0]
speedup_mean  = [t1_mean / m   for m in means]
speedup_ideal = [float(t)      for t in threads_list]
time_ideal    = [t1_mean / t   for t in threads_list]

# --- Dados OpenMP (static/dynamic/guided) para o gráfico comparativo final ---

OMP_CSV_FILE = os.path.join(DIR, "results_omp_raw.csv")

omp_data = defaultdict(lambda: defaultdict(list))

if os.path.isfile(OMP_CSV_FILE):
    with open(OMP_CSV_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row["threads"].strip():
                continue
            key = (row["schedule"], row["chunk"])
            t = int(row["threads"])
            s = float(row["real_s"].replace(",", "."))
            omp_data[key][t].append(s)

# (chave no csv, rótulo, cor, marcador)
OMP_SCENARIOS = [
    (("static", "1"),    "OpenMP static, chunk=1",    "#FF9800", "s"),
    (("static", "100"),  "OpenMP static, chunk=100",  "#E53935", "^"),
    (("dynamic", "1"),   "OpenMP dynamic, chunk=1",   "#8E24AA", "v"),
    (("dynamic", "100"), "OpenMP dynamic, chunk=100", "#6D4C41", "D"),
    (("guided", "0"),    "OpenMP guided",              "#00ACC1", "P"),
]

omp_series = []
for key, label, color, marker in OMP_SCENARIOS:
    if key not in omp_data:
        continue
    t_list  = sorted(omp_data[key].keys())
    box_list = [omp_data[key][t] for t in t_list]
    m       = [statistics.mean(omp_data[key][t]) for t in t_list]
    base    = m[0]
    speedup = [base / v for v in m]
    omp_series.append({
        "label": label, "color": color, "marker": marker,
        "threads": t_list, "means": m, "boxes": box_list, "speedup": speedup,
    })


def read_hardware_info():
    path = os.path.join(DIR, "machine_info.txt")
    fields = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                for key in ("Nome do modelo", "Núcleo(s) por soquete",
                            "Thread(s) per núcleo", "CPU(s)"):
                    prefix = key + ":"
                    if line.strip().startswith(prefix):
                        fields[key] = line.split(":", 1)[1].strip()
    except FileNotFoundError:
        return "Configuração de hardware não disponível (machine_info.txt ausente)"

    model = fields.get("Nome do modelo")
    cores = fields.get("Núcleo(s) por soquete")
    smt   = fields.get("Thread(s) per núcleo")
    cpus  = fields.get("CPU(s)")
    if not model:
        return "Configuração de hardware não disponível (machine_info.txt incompleto)"
    return f"Hardware: {model} — {cores} núcleos físicos, {cpus} threads lógicas (SMT {smt}x)"


HARDWARE_INFO = read_hardware_info()


def plot_speedup_comparison(ax):
    ax.plot(threads_list, speedup_ideal, "--", color="black", linewidth=1.5,
            alpha=0.7, label="Ideal")
    ax.plot(threads_list, speedup_mean, "o-", color="#4CAF50", linewidth=2,
            markersize=6, label="Pthreads")
    for s in omp_series:
        ax.plot(s["threads"], s["speedup"], "-", color=s["color"],
                marker=s["marker"], linewidth=1.5, markersize=5, label=s["label"])
    ax.set_xlabel("Número de threads")
    ax.set_ylabel("Speedup  (T₁ / Tₙ)")
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.grid(True, linestyle="--", alpha=0.5)


def plot_time_comparison(ax):
    ax.fill_between(threads_list, mins, maxs, color="#2196F3", alpha=0.15, label="Pthreads Min–Max")
    ax.plot(threads_list, means,   "o-",  color="#2196F3", linewidth=2, markersize=6, label="Pthreads (média)")
    ax.plot(threads_list, medians, "s--", color="#7E57C2", linewidth=1.5, markersize=5, label="Pthreads (mediana)")
    ax.plot(threads_list, time_ideal, ":", color="black", linewidth=1.5, alpha=0.8, label="Tempo ideal")
    for s in omp_series:
        ax.plot(s["threads"], s["means"], "-", color=s["color"],
                marker=s["marker"], linewidth=1.5, markersize=5, label=s["label"])
    ax.set_xlabel("Número de threads")
    ax.set_ylabel("Tempo real (s)")
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.grid(True, linestyle="--", alpha=0.5)


def plot_distribution_comparison(ax, legend=True, fontsize=7):
    all_series = [("Pthreads", threads_list, boxes, "#4CAF50")]
    all_series += [(s["label"], s["threads"], s["boxes"], s["color"]) for s in omp_series]

    n_series   = len(all_series)
    group_step = 0.8 / n_series
    box_width  = group_step * 0.9

    for j, (label, t_list, box_list, color) in enumerate(all_series):
        offset = (j - (n_series - 1) / 2) * group_step
        positions = [t + offset for t in t_list]
        bp = ax.boxplot(box_list, positions=positions, widths=box_width,
                         patch_artist=True, manage_ticks=False,
                         medianprops=dict(color="black", linewidth=1),
                         flierprops=dict(marker="o", markersize=2))
        for patch in bp["boxes"]:
            patch.set_facecolor(color)
            patch.set_alpha(0.85)

    ax.set_xticks(threads_list)
    ax.set_xticklabels(threads_list)
    ax.set_xlim(min(threads_list) - 0.5, max(threads_list) + 0.5)
    ax.set_xlabel("Número de threads")
    ax.set_ylabel("Tempo real (s)")
    ax.grid(True, linestyle="--", alpha=0.5, axis="y")

    if legend:
        handles = [mpatches.Patch(facecolor=color, label=label) for label, _, _, color in all_series]
        ax.legend(handles=handles, fontsize=fontsize, loc="upper right")


def save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"Salvo: {path}")
    plt.close(fig)

fig, ax = plt.subplots(figsize=(14, 6))
plot_distribution_comparison(ax)
ax.set_title("Distribuição do tempo de execução — Pthreads e OpenMP (box plot)")
fig.text(0.5, -0.02, HARDWARE_INFO, ha="center", fontsize=8, style="italic")
save(fig, "boxplot.png")

fig, ax = plt.subplots(figsize=(9, 6))
plot_time_comparison(ax)
ax.set_title("Tempo de execução × threads — Ideal, Pthreads e OpenMP")
ax.legend(fontsize=8)
fig.text(0.5, -0.02, HARDWARE_INFO, ha="center", fontsize=8, style="italic")
save(fig, "time.png")

fig, ax = plt.subplots(figsize=(9, 6))
plot_speedup_comparison(ax)
ax.set_title("Speedup × threads — Ideal, Pthreads e OpenMP (static/dynamic/guided)")
ax.legend(fontsize=8, loc="upper left")
fig.text(0.5, -0.02, HARDWARE_INFO, ha="center", fontsize=8, style="italic")
save(fig, "speedup.png")

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(26, 6))

plot_distribution_comparison(ax1, fontsize=6)
ax1.set_title("Distribuição do tempo de execução (box plot)")

plot_time_comparison(ax2)
ax2.set_title("Tempo de execução × threads")
ax2.legend(fontsize=6)

plot_speedup_comparison(ax3)
ax3.set_title("Speedup × threads (Ideal, Pthreads, OpenMP)")
ax3.legend(fontsize=6, loc="upper left")

fig.text(0.5, -0.02, HARDWARE_INFO, ha="center", fontsize=8, style="italic")
save(fig, "resumo.png")