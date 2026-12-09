.PHONY: class clean server client docker-build docker-server docker-client

class:
	mkdir -p ./class
	set -x; javac -d class $$(find . -path ./class -prune -o -name "*.java" -print)

clean:
	rm -rf ./class

server:
	java -cp class calculadoraServer

client:
	java -cp class calculadoraClient

docker-build:
	docker compose -f docker/docker-compose.yaml -p calc build

docker-server:
	docker compose -f docker/docker-compose.yaml -p calc up -d server

docker-client:
	docker compose -f docker/docker-compose.yaml -p calc run --rm -it client
