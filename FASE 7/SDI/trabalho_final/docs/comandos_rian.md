# Comandos do Rian — na ordem da apresentação

Rode tudo em `~/SDI_TF`. Blocos `bash` = shell. Blocos `text` = digitados **dentro do cliente** `usuario` (prompt `>`).
Roteiro com o que falar: [roteiro_rian.md](roteiro_rian.md).

---

## Preparação (fora do vídeo)

# 0a - Terminal B: usuário 2 (receptor). Sobe primeiro, o destino precisa existir
```bash
./bin/usuario -id 2 -nome Ana
```

# 0b - Terminal A: usuário 1 (você)
```bash
./bin/usuario -id 1 -nome Rian
```

---

## 1. Cliente

# 1 - Ver coordenador, servidores e alocação (cliente A)
```text
status
```

# 2 - Enviar mensagem do 1 para o 2 (cliente A)
```text
2 Ola do Rian
```

# 3 - Ligar o modo automático 1:N (cliente A); esperar 2 ou 3 mensagens `[auto]`
```text
auto
```

# 4 - Desligar o modo automático (cliente A)
```text
auto
```

# 5 - Sair do cliente (cliente A)
```text
sair
```

# 6 - Modo simulador N:N (shell)
```bash
./bin/usuario -simulador -usuarios 6 -rodadas 6 -intervalo 1500
```

---

## 2. Idempotência

# 7 - Abrir o cliente de novo (shell)
```bash
./bin/usuario -id 1 -nome Rian
```

# 8 - Enviar uma mensagem (cliente A)
```text
2 Ola idempotencia
```

# 9 - Reenviar a última mensagem com o mesmo MSG_ID (cliente A): o ACK volta na hora
```text
duplicar
```

# 10 - Enviar com ID escolhido, 1ª vez (~1 s) (cliente A). O ID não pode ter `_`
```text
reenviar ID-FIXO-001 2 teste de idempotencia
```

# 11 - Mesmo ID, 2ª vez (volta na hora) (cliente A)
```text
reenviar ID-FIXO-001 2 teste de idempotencia
```

# 12 - Log: ACKs reenviados (valor 1) (shell)
```bash
grep -h acks_reenviados logs/servidor_*.json | tail -n 3
```

# 13 - Log: execuções duplicadas de receive_msg (valor 0) e prova do recebimento no servidor do destino (shell)
```bash
grep -h execucoes_duplicadas_receive_msg logs/servidor_*.json | tail -n 3
```

# 14 - Log completo do ID escolhido (shell)
```bash
grep -h "ID-FIXO-001" logs/servidor_*.json
```

# 14b - Opcional: se os logs de cada servidor ficam em hosts diferentes (shell)
```bash
for h in ens5 ens1 ens2 ens3 ens4; do echo "== $h"; ssh -o BatchMode=yes $h "grep -h acks_reenviados ~/SDI_TF/logs/servidor_*.json 2>/dev/null | tail -n 2"; done
```

---

## 3. Métricas

# 15 - Linha de log do servidor (formato JSON Lines) (shell)
```bash
tail -n 3 logs/servidor_0.json
```

# 16 - Linha de log do usuário (shell)
```bash
tail -n 3 logs/usuario_1.json
```

# 17 - Última leitura de cada métrica da Tabela I (shell)
```bash
for m in desbalanceamento desvio_padrao_usuarios usuarios_migrados servidores_ativos_por_necessarios tempo_novo_servidor_operante tempo_desativar_servidor_ocioso execucoes_duplicadas_receive_msg reenvios_por_mensagens acks_reenviados tempo_deteccao_falha tempo_redistribuicao_usuarios mensagens_perdidas_falha tempo_sincronizacao_retorno atraso_replicacao usuarios_sem_servidor mensagens_confirmadas_perdidas; do
  echo "== $m"; grep -h "\"metrica\": \"$m\"" logs/*.json | tail -n 1
done
```

# 18 - Dashboard em http://localhost:48702 (shell, só se ainda não estiver rodando)
```bash
python3 dashboard.py
```

---

## 4. Snapshots

# 19 - Listar os snapshots, um por servidor (shell)
```bash
ls -la dados/
```

# 20 - Conteúdo de um snapshot, formatado (shell)
```bash
python3 -m json.tool dados/estado_servidor_0.json | head -n 60
```

# 21 - Todos os servidores com a mesma versão e o mesmo coordenador (shell)
```bash
grep -o '"versao":[0-9]*,"coordenador":[0-9]*' dados/estado_servidor_*.json
```

# 22 - Versão do coordenador: rodar, enviar `2 teste versao` no cliente, rodar de novo (shell)
```bash
grep -o '"versao":[0-9]*' dados/estado_servidor_0.json
```

# 23 - IDs de mensagens em `processadas` (shell)
```bash
grep -o '"processadas":{[^}]*}' dados/estado_servidor_0.json | head -c 400
```
