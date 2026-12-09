## Parte 2 — Rian (~6:30)

### 2.1 Uso do cliente (~1:30) — `usuario`

- **Uso normal**: `./bin/usuario -id 1 -nome Rian` e enviar `<dest> <texto>`. Mostrar `status` (coordenador, servidores e alocação).
- **Modo `auto`** (1:N): um usuário envia a destinatários aleatórios, com intervalo aleatório.
- **Modo simulador** (N:N): `-simulador -usuarios N -rodadas R -intervalo ms` (`usuario:350-423`).
- **Protocolo** (20 s): `MSG_<id>_<rem>_<dest>_<conteudo>`. O parse usa `SplitN(..., "_", 5)`, então o conteúdo é o último campo e pode conter `_` (`protocolo:23-34`).
- **Falha durante o envio**: com o coordenador fora do ar, o cliente reenvia, redescobre o coordenador e recebe o ACK sem perder a mensagem (`usuario:87-137`).

### 2.2 Idempotência (~2:00) — requisito central do enunciado

**Explicar antes de demonstrar:**
- **ID estável.** O `MSG_ID` é gerado uma vez e **reutilizado em todos os reenvios** (`usuario:87-137`).
- **Registro replicado e persistente.** `Estado.Processadas` guarda os IDs já processados; é replicado às réplicas e salvo em disco.
- **Checagem em dois pontos:**
  - no coordenador, antes de encaminhar (`servidor:1105-1111`): ID já processado → responde `ACK_<id>` sem reexecutar;
  - no servidor de destino (`servidor:1146`).
- **Exclusão por `MSG_ID`.** O mapa `emCurso` (`servidor:1156-1164`) faz uma segunda entrega do mesmo ID **esperar a primeira terminar**, em vez de executar `receive_msg` de novo.
- Só depois de `receive_msg` retornar `true` o ID é marcado como processado, salvo e replicado (`PROCESSED_` → `REPL_`).
- Se o servidor de destino falha no envio, o coordenador redistribui os usuários e reenvia **com o mesmo ID**, então a idempotência também cobre esse caso.

**Demo:**
1. Enviar `2 ola` → `Confirmado: ACK_...`.
2. `duplicar` (`usuario:256-270`) → o ACK volta **na hora**, sem o 1 s do `receive_msg`.
3. `reenviar <msg_id> <dest> <txt>` com um ID escolhido, para mostrar o mesmo efeito.
4. No log: `grep -h acks_reenviados logs/servidor_*.json | tail` (valor 1) e `grep -h execucoes_duplicadas logs/servidor_*.json | tail` (valor **0**).

### 2.3 Métricas (~1:30)

Cada componente grava JSON Lines em `logs/` no formato do enunciado (`{"ts","componente","id","metrica","valor",...}`), via `internal/comum/log.go`. Mostrar uma linha de log real e a tabela abaixo (as 16 métricas da Tabela I existem no código). O dashboard (`python3 dashboard.py`, porta 48702) mostra a última leitura de cada uma, o coordenador atual, a carga por servidor e os eventos críticos.

| Enunciado (Tabela I) | Métrica no log | Emitida por |
|---|---|---|
| Desbalanceamento | `desbalanceamento` | Coordenador |
| Desvio padrão de usuários por servidor | `desvio_padrao_usuarios` | Coordenador |
| Usuários migrados por evento | `usuarios_migrados` (campo `evento`: criacao, remocao, falha, recuperacao_geral) | Coordenador |
| Servidores ativos ÷ ⌈U/5⌉ | `servidores_ativos_por_necessarios` | Coordenador |
| Tempo até o novo servidor operante | `tempo_novo_servidor_operante` | Coordenador |
| Tempo para desativar servidor ocioso | `tempo_desativar_servidor_ocioso` | Coordenador |
| Execuções duplicadas de `receive_msg` (esperado 0) | `execucoes_duplicadas_receive_msg` | Servidor |
| Reenvios ÷ mensagens enviadas | `reenvios_por_mensagens` | Usuário |
| ACKs reenviados | `acks_reenviados` | Servidor |
| Tempo de detecção da falha | `tempo_deteccao_falha` | Coordenador |
| Tempo de redistribuição dos usuários | `tempo_redistribuicao_usuarios` | Coordenador |
| Mensagens perdidas durante a falha (esperado 0) | `mensagens_perdidas_falha` | Usuário e servidor |
| Tempo de sincronização no retorno | `tempo_sincronizacao_retorno` | Servidor |
| Atraso de replicação | `atraso_replicacao` | Servidor (réplica) |
| Usuários sem servidor (esperado 0) | `usuarios_sem_servidor` | Coordenador |
| Mensagens confirmadas e perdidas (esperado 0) | `mensagens_confirmadas_perdidas` | Usuário e servidor |

### 2.4 Snapshots (~1:30) — `protocolo:50-118`

- Como a replicação é passiva, o estado é gravado em **snapshots** para restaurar após falha ou reeleição.
- **Conteúdo do snapshot** (`Estado`): `Versao`, `Coordenador`, `Usuarios` (id→nome), `Alocacao` (usuário→servidor), `Servidores` (id→endereço) e `Processadas` (**IDs** das mensagens já processadas, usados na idempotência; o conteúdo das mensagens não é guardado).
- **Versão**: o coordenador a incrementa a cada evento que altera o estado (criação ou remoção de usuário, servidor novo, mensagem processada, eleição). Todos recebem o mesmo snapshot e a réplica só o aceita se `Versao` for maior ou igual à sua. A gravação em disco é atômica (arquivo temporário + rename).
- **Um arquivo por servidor**: `dados/estado_servidor_<id>.json`. Cada host tem a sua pasta `dados/`. Em um sistema real, cada servidor guardaria o seu snapshot na própria máquina.
- **Mostrar** dois ou três arquivos de `dados/` com a mesma `versao` depois de uma mudança.
- **Em caso de falha**:
  - servidor que volta e acha um coordenador: recebe o estado atual por `SYNC` (não usa o próprio snapshot);
  - nenhum coordenador responde (ex.: todos caíram): restaura o snapshot do disco; usuários e mensagens processadas são recuperados, e os usuários cujo servidor não existe mais são realocados.

---

## Fechamento (~0:30)

- Requisitos demonstrados: distribuição determinística com poucas migrações, scale up e down, idempotência, eleição sem coordenadores duplos, retorno em 5 s com sincronização, replicação versionada e métricas.
- Limitações, em uma frase cada: o snapshot completo cresce com `Processadas` (sem poda), e os usuários falam sempre com o coordenador.
