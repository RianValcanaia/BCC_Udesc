
CXXFLAGS=-O3 -std=c++11 -Wall
RM=rm -f

THREADS_EXEC=mandelbrot_threads
OMP_EXEC=mandelbrot_omp

all: $(THREADS_EXEC) $(OMP_EXEC)

$(THREADS_EXEC): $(THREADS_EXEC).cpp
	$(CXX) $(CXXFLAGS) -pthread $< -o $@

$(OMP_EXEC): $(OMP_EXEC).cpp
	$(CXX) $(CXXFLAGS) -fopenmp $< -o $@

clean:
	$(RM) $(THREADS_EXEC) $(OMP_EXEC) *.o

