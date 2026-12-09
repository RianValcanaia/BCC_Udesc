GO       := go
BIN_DIR  := bin
VENV     := .venv

.PHONY: all build build-sequencial build-paralelo build-itens \
        run-sequencial run-paralelo run-itens venv clean help

all: build

## Compila os binarios em bin/
build: build-sequencial build-paralelo build-itens

build-sequencial:
	$(GO) build -o $(BIN_DIR)/sequencial ./cmd/sequencial

build-paralelo:
	$(GO) build -o $(BIN_DIR)/paralelo ./cmd/paralelo

build-itens:
	$(GO) build -o $(BIN_DIR)/itens ./cmd/itens

## Cria o venv local e instala o matplotlib (necessario para plot.py)
venv:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install matplotlib

## Builda e roda o sequencial. Args: make run-sequencial ARGS="50 50 15 4 2500000 [dataset/4.txt]"
run-sequencial: build-sequencial
	./$(BIN_DIR)/sequencial $(ARGS)

## Builda e roda o paralelo. Args: make run-paralelo ARGS="50 50 20 4 2500000 [dataset/15.txt]"
run-paralelo: build-paralelo
	./$(BIN_DIR)/paralelo $(ARGS)

## Itens homogeneos. Args: make run-itens ARGS="50 50 15 1 600 100000" (altura largura agentes raio itens iteracoes)
run-itens: build-itens
	./$(BIN_DIR)/itens $(ARGS)

clean:
	rm -rf $(BIN_DIR)

help:
	@echo "Alvos disponiveis:"
	@echo "  make build              - builda bin/sequencial e bin/paralelo"
	@echo "  make build-sequencial   - builda so o sequencial"
	@echo "  make build-paralelo     - builda so o paralelo"
	@echo "  make venv               - cria .venv/ e instala matplotlib"
	@echo "  make run-sequencial ARGS=\"[-alpha A] [-k1 K] [-k2 K] [-normalizar=false] altura largura numAgentes raio [iteracoes] [caminhoDataset]\""
	@echo "  make run-paralelo   ARGS=\"altura largura numAgentes raio [iteracoes] [caminhoDataset]\""
	@echo "  make run-itens ARGS=\"altura largura numAgentes raio qtdItens iteracoes\"   (itens homogeneos)"
	@echo "  make clean              - remove bin/"
