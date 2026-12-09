# Roteiro do Rian — Parte 2 (~6:30)

Você começa depois da demo do André (servidores no ar, scale up, falhas e scale down já mostrados). Todos os comandos abaixo rodam em `~/SDI_TF` (os caminhos `logs/` e `dados/` são relativos à pasta onde o processo foi iniciado). A lista só dos comandos, na ordem, está em [comandos_rian.md](comandos_rian.md).

**Convenção:** blocos `bash` rodam no shell. Blocos `text` são digitados **dentro** do cliente `usuario` (prompt `>`).

| Bloco | Tempo |
|---|---|
| 1. Cliente: uso normal, `auto` e simulador | 1:30 |
| 2. Idempotência | 2:00 |
| 3. Métricas | 1:30 |
| 4. Snapshots | 1:30 |

---

## Antes de começar (não vai no vídeo)

Abra **dois terminais** em `~/SDI_TF`. O destinatário precisa existir, senão volta `ERROR_DEST_NOT_FOUND`, então o usuário 2 sobe primeiro.

Terminal B (usuário que recebe):
```bash
./bin/usuario -id 2 -nome Ana
```

Terminal A (você, usuário que envia):
```bash
./bin/usuario -id 1 -nome Rian
```

---

## 1. Cliente: uso normal, auto e simulador (1:30)

### Falar
- "Cada usuário é um cliente que se cadastra com `NEWUSER` e conversa sempre com o **coordenador** por TCP. Se o coordenador mudar, o cliente o redescobre sozinho."
- "O comando `status` mostra o coordenador atual, os servidores ativos e **em qual servidor cada usuário está alocado**."
- "O formato da mensagem é `MSG_<id>_<remetente>_<destino>_<conteúdo>`. O conteúdo é o **último campo**, então pode ter `_`: o parse usa `SplitN` com 5 partes. Quebras de linha viram espaço, para não quebrar o protocolo."
- "O destinatário é o **servidor responsável pelo usuário 2**: o coordenador encaminha a ele, ele executa `receive_msg` (1 s) e devolve o `ACK`. A prova do recebimento está no log do servidor."

### Comandos
Ver a alocação (no cliente A):
```text
status
```

Enviar uma mensagem do usuário 1 para o 2 (no cliente A). Deve voltar `Confirmado: ACK_<id>` depois de ~1 s:
```text
2 Ola do Rian
```

**Modo automático (1:N)**: liga e o usuário 1 manda para destinatários aleatórios, em intervalos aleatórios de até 10 s. Espere duas ou três mensagens `[auto] ...` e desligue:
```text
auto
```
```text
auto
```

Sair do cliente A para liberar o terminal:
```text
sair
```

**Modo simulador (N:N)**: cria vários usuários e todos trocam mensagens entre si. Ele também reenvia a primeira mensagem com o mesmo ID para validar a idempotência:
```bash
./bin/usuario -simulador -usuarios 6 -rodadas 6 -intervalo 1500
```

---

## 2. Idempotência (2:00) — o requisito mais importante

### Falar (explicar antes de demonstrar)
- "O problema: o ACK pode não chegar a tempo e o remetente reenvia. O coordenador também pode reenviar se o servidor de destino cair. Então a **mesma mensagem pode chegar duas ou mais vezes**, e `receive_msg` deve executar **uma só vez**."
- "**Primeiro**: o `MSG_ID` é criado uma vez pelo remetente e **reutilizado em todos os reenvios**."
- "**Segundo**: existe um registro de mensagens já processadas, o `Processadas`. Ele é **replicado** para todos os servidores e **salvo em disco**."
- "**Terceiro**: a checagem acontece em **dois pontos**. No coordenador, antes de encaminhar: se o ID já foi processado, ele responde `ACK` direto, sem encaminhar. E no servidor de destino, de novo."
- "**Quarto**: no destino existe um mapa `emCurso` com um canal por `MSG_ID`. Se duas entregas do mesmo ID chegam **ao mesmo tempo**, a segunda espera a primeira terminar. Assim não há corrida entre a checagem e a marcação."
- "Só depois de `receive_msg` retornar verdadeiro o ID é marcado como processado, salvo e replicado."
- "Se o servidor de destino cair durante o envio, o coordenador redistribui os usuários e reenvia **com o mesmo ID**, então a idempotência também cobre esse caso."

Trechos de código para mostrar (abrir já nas linhas):
- `cmd/usuario/main.go:87-137` — reenvio com o mesmo `MSG_ID`.
- `cmd/servidor/main.go:1105-1111` — checagem no coordenador.
- `cmd/servidor/main.go:1143-1201` — `emCurso`, execução de `receive_msg` e marcação.

### Comandos
No cliente A, abra de novo (`./bin/usuario -id 1 -nome Rian`) e envie uma mensagem:
```text
2 Ola idempotencia
```

Agora o `duplicar`: reenvia a **última mensagem com o mesmo `MSG_ID`**. O ACK volta **na hora**, sem o 1 s do `receive_msg`:
```text
duplicar
```

O mesmo, com um ID escolhido por você. **O ID não pode ter `_`**, senão o parse da mensagem quebra. Rode duas vezes: a primeira demora ~1 s, a segunda volta na hora:
```text
reenviar ID-FIXO-001 2 teste de idempotencia
```
```text
reenviar ID-FIXO-001 2 teste de idempotencia
```

Provar no log. `acks_reenviados` com valor `1` mostra que o ACK foi reenviado sem reexecutar:
```bash
grep -h acks_reenviados logs/servidor_*.json | tail -n 3
```

E `execucoes_duplicadas_receive_msg` com valor `0` mostra que `receive_msg` **nunca rodou duas vezes** para o mesmo ID. As linhas com `remetente` e `destino` são a prova do recebimento no servidor do usuário 2:
```bash
grep -h execucoes_duplicadas_receive_msg logs/servidor_*.json | tail -n 3
```

O log do ID escolhido, do início ao fim:
```bash
grep -h "ID-FIXO-001" logs/servidor_*.json
```

> Se os servidores estiverem em hosts diferentes e a pasta `logs/` não for compartilhada, o log do servidor do destinatário está na máquina dele. Use o laço por ssh do arquivo de comandos.

### Se o professor perguntar
- *"E se duas entregas chegarem juntas?"* → `emCurso`: a segunda espera a primeira e só devolve o ACK.
- *"E se o coordenador cair depois do `receive_msg`?"* → o servidor de destino já gravou o ID em disco; no reenvio ele reconhece o ID e devolve o ACK sem reexecutar. (Confirmar no ensaio antes de afirmar no vídeo.)

---

## 3. Métricas (1:30)

### Falar
- "Cada componente grava as próprias métricas em **JSON Lines**, uma por linha, no formato do enunciado: `ts`, `componente`, `id`, `metrica` e `valor`, mais campos extras do evento."
- "Coordenador, servidor e usuário têm cada um o seu arquivo: `logs/servidor_<id>.json` e `logs/usuario_<id>.json`."
- "As 16 métricas da Tabela I existem no código. As que têm valor esperado **zero** são as de correção: `execucoes_duplicadas_receive_msg`, `mensagens_perdidas_falha`, `usuarios_sem_servidor` e `mensagens_confirmadas_perdidas`."
- "O enunciado diz que as agregadas, como desvios e razões, são calculadas depois por script. Aqui o dashboard mostra o último valor de cada métrica."

| Enunciado (Tabela I) | Métrica no log | Emitida por |
|---|---|---|
| Desbalanceamento | `desbalanceamento` | Coordenador |
| Desvio padrão de usuários por servidor | `desvio_padrao_usuarios` | Coordenador |
| Usuários migrados por evento | `usuarios_migrados` (campo `evento`) | Coordenador |
| Servidores ativos ÷ ⌈U/5⌉ | `servidores_ativos_por_necessarios` | Coordenador |
| Tempo até o novo servidor operante | `tempo_novo_servidor_operante` | Coordenador |
| Tempo para desativar servidor ocioso | `tempo_desativar_servidor_ocioso` | Coordenador |
| Execuções duplicadas de `receive_msg` (0) | `execucoes_duplicadas_receive_msg` | Servidor |
| Reenvios ÷ mensagens enviadas | `reenvios_por_mensagens` | Usuário |
| ACKs reenviados | `acks_reenviados` | Servidor |
| Tempo de detecção da falha | `tempo_deteccao_falha` | Coordenador |
| Tempo de redistribuição dos usuários | `tempo_redistribuicao_usuarios` | Coordenador |
| Mensagens perdidas durante a falha (0) | `mensagens_perdidas_falha` | Usuário e servidor |
| Tempo de sincronização no retorno | `tempo_sincronizacao_retorno` | Servidor |
| Atraso de replicação | `atraso_replicacao` | Servidor (réplica) |
| Usuários sem servidor (0) | `usuarios_sem_servidor` | Coordenador |
| Mensagens confirmadas e perdidas (0) | `mensagens_confirmadas_perdidas` | Usuário e servidor |

Código: `internal/comum/log.go` (formato) e `cmd/servidor/main.go:765-816` (métricas de distribuição).

### Comandos
Uma linha de log real do servidor, para mostrar o formato:
```bash
tail -n 3 logs/servidor_0.json
```

E uma do usuário:
```bash
tail -n 3 logs/usuario_1.json
```

A última leitura de **cada** métrica da tabela, de uma vez (as que ainda não ocorreram ficam sem linha):
```bash
for m in desbalanceamento desvio_padrao_usuarios usuarios_migrados servidores_ativos_por_necessarios tempo_novo_servidor_operante tempo_desativar_servidor_ocioso execucoes_duplicadas_receive_msg reenvios_por_mensagens acks_reenviados tempo_deteccao_falha tempo_redistribuicao_usuarios mensagens_perdidas_falha tempo_sincronizacao_retorno atraso_replicacao usuarios_sem_servidor mensagens_confirmadas_perdidas; do
  echo "== $m"; grep -h "\"metrica\": \"$m\"" logs/*.json | tail -n 1
done
```

Dashboard (se o André ainda não o abriu), em `http://localhost:48702`:
```bash
python3 dashboard.py
```

---

## 4. Snapshots (1:30)

### Falar
- "Como a replicação é **passiva**, o coordenador guarda o estado e o replica; para restaurar depois de uma falha ou reeleição, cada servidor grava um **snapshot** em `dados/estado_servidor_<id>.json`."
- "Cada servidor tem o seu snapshot. Aqui a pasta `dados/` reúne todos, mas em um sistema real cada um ficaria na máquina do respectivo servidor."
- "O snapshot guarda: `versao`, `coordenador`, os `usuarios` (id e nome), a `alocacao` (usuário → servidor), os `servidores` (id → endereço) e `processadas`, que são os **IDs** das mensagens já processadas. O conteúdo das mensagens **não** é guardado."
- "Os IDs em `processadas` servem à idempotência: é o registro que impede reprocessar uma mensagem quando ela é reenviada ou quando o estado é replicado."
- "A `versao` é incrementada pelo coordenador a cada evento que altera o estado: criar ou remover usuário, servidor novo, mensagem processada, eleição. **Todos recebem o mesmo snapshot** e a réplica só o aceita se a versão for igual ou maior que a sua. A gravação é atômica: arquivo temporário e `rename`."
- "**Em caso de falha**: um servidor que volta e encontra um coordenador recebe o estado atual por `SYNC`. Se **nenhum coordenador responde**, por exemplo quando todos caíram, ele restaura o próprio snapshot: usuários, mensagens processadas e alocação voltam do disco, e quem estava em servidor que não existe mais é realocado."

Código: `internal/comum/protocolo.go:50-118` (`Estado`, `SalvarEstado`, `CarregarEstado`) e `cmd/servidor/main.go:737-763` (`replicarEstado`) e `:867-903` (`REPL_`).

### Comandos
Os snapshots, um por servidor:
```bash
ls -la dados/
```

O conteúdo de um deles, formatado:
```bash
python3 -m json.tool dados/estado_servidor_0.json | head -n 60
```

**Todos com a mesma versão e o mesmo coordenador** (prova de que recebem o mesmo snapshot):
```bash
grep -o '"versao":[0-9]*,"coordenador":[0-9]*' dados/estado_servidor_*.json
```

Mostrar a versão subindo. Rode este comando, envie uma mensagem no cliente (`2 teste versao`) e rode de novo:
```bash
grep -o '"versao":[0-9]*' dados/estado_servidor_0.json
```

O ID da mensagem entrou em `processadas` (o `head -c` evita despejar tudo):
```bash
grep -o '"processadas":{[^}]*}' dados/estado_servidor_0.json | head -c 400
```

---

## Fechamento (os dois, ~0:30)

- Requisitos demonstrados: distribuição determinística com poucas migrações, scale up e down, idempotência, eleição sem coordenadores duplos, retorno em 5 s com sincronização, replicação versionada e métricas.
- Limitações, em uma frase cada: o snapshot completo cresce com `Processadas` (sem poda), e os usuários falam sempre com o coordenador, que encaminha ao servidor do destinatário.
- **Não dizer** que o envio automático segue `Tn = max(Tmin, T0·rⁿ)`: essa fórmula do enunciado ainda **não está implementada**. Diga que o intervalo é aleatório até 10 s.
