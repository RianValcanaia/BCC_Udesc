#include <complex>
#include <iostream>
#include <cstdlib>
#include <omp.h>

/*
    compilar:
        g++ mandelbrot_omp.cpp -O3 -fopenmp -o mandelbrot_omp

    executar (schedule/chunk vêm do ambiente, não do código):
        OMP_SCHEDULE="static,1" ./mandelbrot_omp < mandelbrot.in
*/

using namespace std;

int main() {
    int max_row, max_column, max_n, n_threads;

    cin >> max_row;
    cin >> max_column;
    cin >> max_n;
    cin >> n_threads;

    omp_set_num_threads(n_threads);

    // criar matriz
    char *mat = (char *)malloc(sizeof(char) * max_row * max_column);

    #pragma omp parallel for schedule(runtime)
    for (int r = 0; r < max_row; ++r) {
        for (int c = 0; c < max_column; ++c) {
            complex<float> z;
            int n = 0;

            while (abs(z) < 2 && ++n < max_n) {
                z = z * z + decltype(z)(
                    (float)c * 2 / max_column - 1.5,
                    (float)r * 2 / max_row - 1
                );
            }
            mat[r * max_column + c] = (n == max_n ? '#' : '.');
        }
    }

    free(mat);

    return 0;
}
