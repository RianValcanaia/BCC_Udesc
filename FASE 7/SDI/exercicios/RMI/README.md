# Sistema de matrícula com RMI

Implementação de um sistema de matrícula escolar usando Java RMI, dividido em três serviços remotos independentes: `Aluno`, `Turma` e `Secretaria`. Cada um roda em seu próprio processo, e a `Secretaria` orquestra os outros dois para matricular e cancelar matrícula de alunos em turmas.

### Arquitetura

Cada serviço segue o padrão `Service` (interface remota) / `Servent` (implementação) / `Server` (processo que sobe o RMI registry e publica o serviço):

| Serviço | Interface | Implementação | Bootstrap | Porta |
|---|---|---|---|---|
| Aluno | `AlunoService` | `AlunoServent` | `AlunoServer` | 7000 |
| Turma | `TurmaService` | `TurmaServent` | `TurmaServer` | 7010 |
| Secretaria | `SecretariaService` | `SecretariaServent` | `SecretariaServer` | 7020 |

- `AlunoServent` e `TurmaServent` persistem os dados em CSV (`aluno.csv` e `turma.csv`), lidos ao iniciar e regravados a cada alteração.
- `TurmaServent` não guarda os dados completos do aluno — só a matrícula — e resolve o restante consultando `AlunoService`  via RMI.
- `SecretariaServent` não guarda estado próprio: recebe referências remotas de `AlunoService` e `TurmaService` e delega as operações.

Por isso, a ordem de inicialização importa: `AlunoServer` precisa estar no ar antes do `TurmaServer`, e ambos antes do `SecretariaServer`.

### Compilar

```bash
make class
```

### Rodar

Cada servidor aceita os hosts dos serviços dos quais depende como argumento (padrão `localhost` se omitido):

```bash
# máquina do Aluno
make aluno-server

# máquina da Turma (precisa do host do Aluno)
java -cp ./class TurmaServer <host-aluno>

# máquina da Secretaria (precisa dos hosts do Aluno e da Turma)
java -cp ./class SecretariaServer <host-aluno> <host-turma>
```

Para rodar tudo localmente de uma vez:

```bash
make server
```

Para derrubar os processos

```bash
make server-down
```

### Testar

```bash
make test
```

### Limpar artefatos gerados

```bash
make clean
```

### Nota

A pasta [testes/](testes/) contém outros exemplos de RMI usados só como aprendizado e não faz parte deste trabalho, pode ser ignorada. O `make class` já a exclui da compilação.

