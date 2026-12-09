.PHONY: class clean aluno-server turma-server secretaria-server server server-down client test

class:
	mkdir -p ./class
	javac -d class $$(find . -path ./testes -prune -o -name "*.java" -print)

clean:
	rm -rf ./class aluno.csv turma.csv

aluno-server:
	java -cp ./class AlunoServer

turma-server:
	java -cp ./class TurmaServer localhost

secretaria-server:
	java -cp ./class SecretariaServer localhost localhost

server:
	java -cp ./class AlunoServer & \
	sleep 1; \
	java -cp ./class TurmaServer localhost & \
	sleep 1; \
	java -cp ./class SecretariaServer localhost localhost & \
	wait

server-down:
	-pkill -f "cp ./class AlunoServer"
	-pkill -f "cp ./class TurmaServer"
	-pkill -f "cp ./class SecretariaServer"

client:
	java -cp ./class Client localhost localhost localhost

test: clean class
	java -cp ./class AlunoServer & \
	ALUNO_PID=$$!; \
	sleep 1; \
	java -cp ./class TurmaServer localhost & \
	TURMA_PID=$$!; \
	sleep 1; \
	java -cp ./class SecretariaServer localhost localhost & \
	SECRETARIA_PID=$$!; \
	sleep 1; \
	java -cp ./class Client localhost localhost localhost; \
	kill $$ALUNO_PID $$TURMA_PID $$SECRETARIA_PID 2>/dev/null
