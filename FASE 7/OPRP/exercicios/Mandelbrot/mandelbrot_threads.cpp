#include <complex>
#include <iostream>
#include <pthread.h>
#include <cstdlib>

using namespace std;

char **mat;

struct thread_data {
    int t_id;
    int start_row;
    int end_row;

    int max_row;
    int max_column;
    int max_n;
};

void *mandel_thread(void *a) {
    thread_data *data = (thread_data *)a;

    for (int r = data->start_row; r < data->end_row; ++r) {
        for (int c = 0; c < data->max_column; ++c) {
            complex<float> z;
            int n = 0;

            while (abs(z) < 2 && ++n < data->max_n) {
                z = z * z + decltype(z)(
                    (float)c * 2 / data->max_column - 1.5,
                    (float)r * 2 / data->max_row - 1
                );
            }
            mat[r][c] = (n == data->max_n ? '#' : '.');
        }
    }
    pthread_exit(NULL);
}

// void *mandel_thread(void *a) {
//     thread_data *data = (thread_data *)a;
//
//     for (int r = data->start_row; r < data->end_row; ++r) {
//         for (int c = 0; c < data->max_column; ++c) {
//             float zr = 0, zi = 0;
//             int n = 0;
//
//             while (zr * zr + zi * zi < 4 && ++n < data->max_n) {
//                 float new_zr = zr * zr - zi * zi + (float)c * 2 / data->max_column - 1.5;
//                 zi = 2 * zr * zi + (float)r * 2 / data->max_row - 1;
//                 zr = new_zr;
//             }
//             mat[r][c] = (n == data->max_n ? '#' : '.');
//         }
//     }
//     pthread_exit(NULL);
// }

int main() {
    int max_row, max_column, max_n, n_threads;

    cin >> max_row;
    cin >> max_column;
    cin >> max_n;
    cin >> n_threads;

    // criar matriz
    char *block = (char *)malloc(sizeof(char) * max_row * max_column);
    mat = (char **)malloc(sizeof(char *) * max_row);

    for (int i = 0; i < max_row; i++) mat[i] = &block[i * max_column];

    // criar as threads
    pthread_t threads[n_threads];
    thread_data data[n_threads];

    // distribuindo a carga de trabalho para as threads
    int rows_per_thread = max_row / n_threads;
    int extra_rows = max_row % n_threads;

    int next_row = 0;

    for (int i = 0; i < n_threads; i++) {
        data[i].t_id = i;
        data[i].max_row = max_row;
        data[i].max_column = max_column;
        data[i].max_n = max_n;

        int rows_for_this_thread = rows_per_thread + (i < extra_rows ? 1 : 0);

        data[i].start_row = next_row;
        data[i].end_row = next_row + rows_for_this_thread;

        next_row = data[i].end_row;

        int rc = pthread_create(&threads[i], NULL, mandel_thread, (void *) &data[i]);

        if (rc){
            cout << "Erro ao criar a thread " << i << endl;
            exit(-1);
        }
    }

    // esperar threads
    for (int i = 0; i < n_threads; i++) {
        pthread_join(threads[i], NULL);
    }

    // printa a matriz
    // for (int r = 0; r < max_row; ++r) {
    //     for (int c = 0; c < max_column; ++c) cout << mat[r][c];
    //     cout << '\n';
    // }

    free(block);
    free(mat);

    return 0;
}