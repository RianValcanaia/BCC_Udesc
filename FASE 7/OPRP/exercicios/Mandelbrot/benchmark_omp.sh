#!/usr/bin/env bash
# benchmark_omp.sh — mede tempo de execução para os cenários OpenMP
# (static/dynamic com chunk=1 e chunk=N, e guided), para 1..N_MAX threads
# Saída: results_omp_raw.csv  (schedule,chunk,threads,run,real_s)

EXEC=./mandelbrot_omp
INPUT=mandelbrot.in
RUNS=10
N_MAX=$(nproc)
N_CHUNK=100    
OUTPUT=results_omp_raw_real.csv

# Lê as 3 primeiras linhas do arquivo de entrada (max_row, max_column, max_n)
MAX_ROW=$(sed -n '1p' "$INPUT")
MAX_COL=$(sed -n '2p' "$INPUT")
MAX_N=$(sed -n '3p' "$INPUT")

# Cada entrada: "valor passado em OMP_SCHEDULE|rótulo do chunk salvo no csv"
SCENARIOS=(
    "static,1|1"
    "static,${N_CHUNK}|${N_CHUNK}"
    "dynamic,1|1"
    "dynamic,${N_CHUNK}|${N_CHUNK}"
    "guided|0"
)

echo "Parâmetros: ${MAX_ROW}x${MAX_COL}, max_n=${MAX_N}"
echo "Threads: 1 até ${N_MAX}, ${RUNS} execuções cada, ${#SCENARIOS[@]} cenários OpenMP"
echo ""
echo "schedule,chunk,threads,run,real_s" > "$OUTPUT"

# Arquivo temporário de input
TMPINPUT=$(mktemp)
trap 'rm -f "$TMPINPUT"' EXIT

for scenario in "${SCENARIOS[@]}"; do
    omp_schedule="${scenario%%|*}"
    chunk_label="${scenario##*|}"
    schedule_name="${omp_schedule%%,*}"

    export OMP_SCHEDULE="$omp_schedule"

    echo "=== OMP_SCHEDULE=${omp_schedule} ==="

    for t in $(seq 1 "$N_MAX"); do
        printf '%s\n' "$MAX_ROW" "$MAX_COL" "$MAX_N" "$t" > "$TMPINPUT"
        echo -n "  threads=$t executando ${RUNS}x:"

        for run in $(seq 1 "$RUNS"); do
            # Mede em nanosegundos — inteiro, sem locale, sem vírgula
            t_start=$(date +%s%N)
            "$EXEC" < "$TMPINPUT" > /dev/null
            t_end=$(date +%s%N)

            # Converte para segundos com 4 casas (divisão inteira de ns → s)
            elapsed_s=$(awk "BEGIN{printf \"%.4f\", ($t_end - $t_start) / 1e9}")

            echo -n " ${elapsed_s}s"
            echo "${schedule_name},${chunk_label},${t},${run},${elapsed_s}" >> "$OUTPUT"
        done

        echo ""
    done

    echo ""
done

unset OMP_SCHEDULE
echo "Resultados brutos salvos em $OUTPUT"
