#!/usr/bin/env bash
# machine_info.sh — coleta informações da máquina usada no benchmark
# Saída: machine_info.txt

OUTPUT=machine_info.txt

{
    echo "=== MACHINE INFO ==="
    echo "Generated: $(date)"
    echo "Hostname:  $(hostname)"
    echo ""

    echo "--- CPU ---"
    lscpu
    echo ""

    echo "--- Memory ---"
    free -h
    echo ""

    echo "--- OS ---"
    uname -a
    cat /etc/os-release
    echo ""

    echo "--- Compiler ---"
    g++ --version
} > "$OUTPUT"

echo "Salvo em $OUTPUT"