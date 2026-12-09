#!/usr/bin/env bash
# benchmark.sh — mede tempo de execução para 1..N_MAX threads
# Saída: results_raw.csv  (uma linha por execução: threads,run,real_s)

EXEC=./mandelbrot
INPUT=mandelbrot.in
RUNS=10
N_MAX=$(nproc)
OUTPUT=results_raw.csv

# Lê as 3 primeiras linhas do arquivo de entrada (max_row, max_column, max_n)
MAX_ROW=$(sed -n '1p' "$INPUT")
MAX_COL=$(sed -n '2p' "$INPUT")
MAX_N=$(sed -n '3p' "$INPUT")

echo "Parâmetros: ${MAX_ROW}x${MAX_COL}, max_n=${MAX_N}"
echo "Threads: 1 até ${N_MAX}, ${RUNS} execuções cada"
echo ""
echo "threads,run,real_s" > "$OUTPUT"

# Arquivo temporário de input
TMPINPUT=$(mktemp)
trap 'rm -f "$TMPINPUT"' EXIT

for t in $(seq 1 "$N_MAX"); do
    printf '%s\n' "$MAX_ROW" "$MAX_COL" "$MAX_N" "$t" > "$TMPINPUT"
    echo -n "Threads=$t  executando ${RUNS}x:"

    for run in $(seq 1 "$RUNS"); do
        # Mede em nanosegundos — inteiro, sem locale, sem vírgula
        t_start=$(date +%s%N)
        "$EXEC" < "$TMPINPUT" > /dev/null
        t_end=$(date +%s%N)

        # Converte para segundos com 4 casas (divisão inteira de ns → s)
        elapsed_s=$(awk "BEGIN{printf \"%.4f\", ($t_end - $t_start) / 1e9}")

        echo -n " ${elapsed_s}s"
        echo "$t,$run,$elapsed_s" >> "$OUTPUT"
    done

    echo ""
done

echo ""
echo "Resultados brutos salvos em $OUTPUT"