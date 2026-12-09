.PHONY: build test clean

build:
	go build -o monitor
	docker build -t monitor_docker .

test: build
	docker network create --driver bridge --subnet 172.100.100.0/28 m_net 2>/dev/null || true
# roda um container em detached mode
	docker run --rm -it -d --name m1 --network m_net monitor_docker 224.0.0.1 5
# roda um segundo no proprio terminal para ver printando
	docker run --rm -it --name m2 --network m_net monitor_docker 224.0.0.1 2

clean:
	docker rm -f m1 m2 2>/dev/null || true
	docker network rm m_net 2>/dev/null || true
	rm -f monitor