# Roteiro do vídeo

- **André** — decisões de projeto, subida do servidor, detecção de falhas, eleição, escalabilidade (~7:30).
- **Rian** — cliente de usuário, idempotência, métricas e snapshots (~6:30).
- **Os dois** — fechamento (~0:30).

Convenção das referências de código: `servidor` = `cmd/servidor/main.go`, `usuario` = `cmd/usuario/main.go`, `protocolo` = `internal/comum/protocolo.go`. Os números de linha valem para a versão atual: reconferir se o código mudar.

---

## Parte 1 — André (~7:30)

### 1.1 Decisões de projeto (~1:30)

- **Eleição: Bully não preemptivo.**
  - Um servidor só assume a coordenação se nenhum servidor de ID maior estiver vivo.
  - Quando um servidor de ID maior volta, ele **não** retoma o posto: sincroniza e entra como réplica.
  - Consequência: o coordenador nem sempre é o de maior ID. Além disso, o coordenador inicial é o ID 0, por definição do enunciado.
  - Única exceção: se dois servidores se declaram coordenador nos heartbeats, vence o de maior ID (`servidor:257-269`).
- **Detecção de falhas: heartbeat por UDP multicast.**
  - Cada servidor envia `HB_<id>_<coord>` a cada 500 ms para o grupo multicast e todos escutam.
  - Sem heartbeat por `TIMEOUT_MS` (4 s), o servidor é considerado falho.
  - Multicast: um envio alcança todos, e uma perda ocasional é absorvida pelo timeout.
- **Replicação passiva (primário–backup).**
  - O coordenador é o primário: a cada mudança incrementa a `Versao` e envia o estado completo às réplicas (`REPL_<json>`).
  - Quem executa o `receive_msg` é o servidor do destinatário, que avisa o coordenador com `PROCESSED_<id>` para ele replicar.
- **Transportes.** TCP entre usuário<->oordenador, comandos de controle e replicação (confiável, ordenado). UDP só para heartbeat.

### 1.2 Código: subindo o servidor (~2:30) — `servidor`

1. **Supervisor e worker** (`servidor:154-200`).
   - `./bin/servidor -id N` roda `supervisionar`, que lança o próprio binário com `-worker`.
   - Worker termina com erro (ex.: `KILL`) → espera **5 s** e relança com `-retorno`.
   - Exit 0 (`SHUTDOWN` de ocioso ou Ctrl+C) → não relança. Exit 2 (porta ocupada) → não relança.
2. **Worker** (`servidor:75-150`).
   - Carrega o `.env` com `CarregarConfig` e monta a struct `Servidor` (`servidor:35-56`): `coord`, `estado`, `vivos`, `emCurso`.
   - Abre o listener TCP e define o papel:
     - `-retorno` → `sincronizarNoRetorno` (`servidor:202-242`): pede `SYNC_<id>` ao coordenador, recebe o estado e **só então** fica pronto;
     - id 0 sem outro coordenador → coordenador inicial;
     - demais → réplica.
3. **Heartbeats**: `EnviarHeartbeats` e `OuvirHeartbeats` (`internal/comum/heartbeat.go`), mais `receberHeartbeat` (`servidor:244-299`).
4. **Eleição**: `verificarTimeouts` (`servidor:314-362`) detecta o coordenador falho e chama `iniciarEleicao` (`servidor:365-405`):
   - manda `ELECTION_<id>` apenas aos IDs maiores;
   - se ninguém responde, `assumirCoordenacao` (`servidor:407-440`): `COORDINATOR_<id>` a todos, aviso ao Cadastro do novo IP/porta e redistribuição dos órfãos.

### 1.3 Demo (~3:30)

1. **Subir o servidor 0** e criar muitos usuários com o simulador (`-simulador -usuarios 12`).
   - Mostrar o **scale up**: sem vaga, `criarNovoServidor` (`servidor:592-630`) sobe um processo local ou, em outro host, por ssh/scp (`servidor:633-682`), escolhido em round-robin sobre `SERVER_HOSTS`, e avisa o Cadastro com `NEWID`.
   - Mostrar a **alocação**: menor carga primeiro, empate no menor ID (`servidor:483-530`). Quem já está alocado não se move; só os órfãos migram quando um servidor cai.
2. **Matar uma réplica**: os usuários dela migram (`tempo_redistribuicao_usuarios`).
3. **Matar o coordenador**: ver a eleição (`eleito_coordenador`), o novo endereço no Cadastro e o servidor antigo voltando em 5 s como **réplica** depois do `SYNC`.
4. **Matar todos os servidores**: todos voltam juntos.
   - Explicação (a confirmar no ensaio): nenhum encontra coordenador vivo, então cada um restaura o snapshot do disco e se declara coordenador, e cada um cria servidores para os usuários órfãos. Por isso aparecem servidores em dobro.
   - Em seguida os heartbeats convergem para um só coordenador, pelo desempate do maior ID.**exceto o coordenador**, e o sistema fica com ⌈U/5⌉ servidores.
5. **Fechar a parte** respondendo por que o coordenador pode não ser o de maior ID (Bully sem preempção, item 1.1).

---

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

---

## Quadro de tempo

| Bloco | Quem | Tempo |
|---|---|---|
| 1.1 Decisões | André | 1:30 |
| 1.2 Código do servidor | André | 2:30 |
| 1.3 Demo (scale up, falhas, scale down) | André | 3:30 |
| 2.1 Cliente | Rian | 1:30 |
| 2.2 Idempotência | Rian | 2:00 |
| 2.3 Métricas | Rian | 1:30 |
| 2.4 Snapshots | Rian | 1:30 |
| Fechamento | Os dois | 0:30 |
| **Total** | | **≈ 14:30** |

Se estourar o tempo, corte primeiro do 2.3 (deixe só a tabela) e nunca da idempotência.

---