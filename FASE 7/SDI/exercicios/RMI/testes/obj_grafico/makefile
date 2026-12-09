.PHONY: classes clean run-server run-client

default: classes

classes:
	mkdir -p class
	set -x; javac -d class $$(find . -path ./exemplo_professor -prune -o -name "*.java" -print)

clean:
	rm -rf ./class

run-server:
	set -x; java -cp class ShapeListServer

run-client:
	java -cp class ShapeListClient