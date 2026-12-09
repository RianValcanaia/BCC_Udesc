#include <complex>
#include <iostream>
#include <mpi.h>

// mpic++ mandelbrot.cpp -o mandel
// mpirun --mca btl_tcp_if_include 10.20.221.0/24 -np 8 --machinefile hosts.txt ./a.out < entrada.in

using namespace std;

int main(int argc, char **argv){
    int rank, size;
    int sendbuffer, *rcvbuffer;
	int max_row, max_column, max_n;
    int param[3];
    char *mat = NULL;

    MPI_Init(&argc, &argv);

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    // mestre recebe os dados 
    if (rank == 0){
        cin >> param[0]; // max_row
        cin >> param[1]; // max_column 
        cin >> param[2]; // max_n
    }
    
    //======= TODOS VAO PROCESSAR (INCLUSIVE MESTRE) =====
    // (parametros que vou enviar, qtd de parametros, tipo, endr. do que manda, comunicacao gp)
    MPI_Bcast(param, 3, MPI_INT, 0, MPI_COMM_WORLD);

    max_row = param[0]; max_column = param[1]; max_n = param[2];

    // nao considero por enquanto se um bloco fica com mais trabalho que outro
    int work_row = max_row / size;   
    int block_size = work_row * max_column;

    // mestre cria a matriz que ira receber os dados.
    if (rank == 0) mat = (char *)malloc(block_size * size);

    // cada operario recebe um bloco para trabalho
    char *block = (char *)malloc(block_size);
    int f_row = rank * work_row;

    for (int r = 0; r < work_row; ++r) {
        int this_row = f_row + r;
        for (int c = 0; c < max_column; ++c) {
            complex<float> z; int n = 0;
            while (abs(z) < 2 && ++n < max_n)
                z = z*z + decltype(z)((float)c * 2 / max_column - 1.5,
                                    (float)this_row * 2 / max_row - 1);
            block[r * max_column + c] = (n == max_n ? '#' : '.');
        }
    }
    // automagicamente isso aqui está recebendo os trabalhos e montando certo
    // (dados que eu envio, qtd enviada, tipo, onde o mestre recebe, qtd recebida de cada proceso, tipo recebido, o mestre, comunicador)
    MPI_Gather(block, block_size, MPI_CHAR, mat, block_size, MPI_CHAR, 0, MPI_COMM_WORLD);

    if (rank == 0) { 
        for (int r = 0; r < max_row; ++r) {
            for (int c = 0; c < max_column; ++c)
                cout << mat[r * max_column + c];
            cout << '\n';
        }
        free(mat); 
    }
    free(block);
    MPI_Finalize();

}