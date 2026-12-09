# Mandelbrot com pthreads

Implementação paralela utilizando threads do conjunto de Mandelbrot, com benchmark de aceleração em função do número de threads. Enunciado original em [mandelbrot.pdf](mandelbrot.pdf).

### Paralelização

O trabalho é dividido por **linhas**: cada thread recebe uma faixa `[start_row, end_row)` de linhas da matriz para trabalhar, calculada da seguinte maneira.

- `rows_per_thread = max_row / n_threads`
- o resto da divisão é distribuído uma linha extra por vez às primeiras threads.

### Compilar

```bash
make
```

### Rodar uma vez

A entrada vem via stdin, com 4 inteiros: `max_row`, `max_column`, `max_n` (máximo de iterações) e `n_threads`. Exemplo em [mandelbrot.in](mandelbrot.in):

```bash
time ./mandelbrot < mandelbrot.in
```

A impressão da matriz no stdout está comentada em `main()` (só o cálculo é feito), descomente para ver o desenho.

## Resultados

Benchmark rodado em um AMD Ryzen 7 5825U (8 núcleos físicos / 16 threads via SMT, ver `machine_info.txt`), entrada de 2300×790 pixels e `max_n = 4800`:

![Resumo dos gráficos](graficos/resumo.png)

| Threads | Tempo médio (s) | Speedup |
|---:|---:|---:|
| 1  | 53,0 | 1,0x |
| 2  | 26,0 | 2,0x |
| 4  | 22,0 | 2,4x |
| 8  | 14,7 | 3,6x |
| 12 | 11,0 | 4,8x |
| 16 | 9,0  | 5,9x |

O speedup cresce de forma consistente até por volta de 8 threads (próximo do número de núcleos físicos), mas depois passa a crescer bem mais devagar, de 8 para 16 threads o tempo só cai de 14,7s para 9,0s, longe do ideal linear (que levaria a ~6,6s). Isso é esperado: acima de 8 threads a máquina passa a depender de **SMT/hyperthreading** (2 threads lógicas por núcleo físico disputando as mesmas unidades de execução), que ajuda bem menos que núcleos físicos adicionais. Também há alguma variação ponto a ponto (ex.: 3 threads mediu pior que 2 threads), provável ruído do sistema (outros processos, agendamento do SO) e/ou desbalanceamento de carga entre threads. Os gráficos completos (`graficos/*.png`) mostram essa curva e a dispersão entre as 10 execuções de cada configuração.

