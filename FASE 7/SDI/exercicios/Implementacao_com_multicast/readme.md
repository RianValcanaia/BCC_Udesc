# Detector de Falhas de Omissão com Multicast IP

## Descrição

Cada instância monitora a disponibilidade dos demais monitores do grupo contando quantos heartbeats recebe de cada um deles a cada intervalo de tempo.

O processo roda três tarefas concorrentes:
- **Receiver**: escuta o socket multicast e, a cada pacote recebido, incrementa o contador do IP de origem na tabela interna.
- **Sender**: a cada `intervalo_monitoramento`, monta uma string com o estado atual da tabela e envia para o multicast.
- **Atualizador**: a cada `intervalo_monitoramento`, calcula a disponibilidade de cada serviço conhecido (`recebidos / máximo já recebido na janela`), atualiza o  máximo histórico e zera o contador da janela.

## Como executar

### Local 

```bash
go build -o monitor
./monitor IP_multicast intervalo_monitoramento
```

Exemplo:

```bash
./monitor 224.0.0.1 5
```

### Via Make

```bash
make build   # builda o ./monitor
make test    # sobe dois monitores em uma rede docker
make clean   # remove os containers, a rede e o binário
```