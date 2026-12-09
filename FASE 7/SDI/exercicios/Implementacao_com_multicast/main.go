package main

import (
	"fmt"
	"net"
	"os"
	"strconv"
	"strings"
	"sync"
	"time"
)

type Disponibilidade struct {
	Cont int
	Max  int
	Disp float64
}

const port string = "8881"

func main() {
	// ./monitor IP_multicast intervalo_atualizacao
	ip_multicast := "224.0.0.1"
	t_atualizacao := 1 * time.Second

	if len(os.Args) > 2 {
		ip_multicast = os.Args[1]

		valor, erro := strconv.Atoi(os.Args[2])
		if erro != nil {
			fmt.Printf("Erro ao receber argumento: %s\n", erro)
			return
		}

		t_atualizacao = time.Duration(valor) * time.Second
	}

	ip_port := ip_multicast + ":" + port
	fmt.Printf("Atualizando a cada %s\n", t_atualizacao)

	monitor := make(map[string]Disponibilidade)
	var mu sync.Mutex

	go multicastReceiver(ip_port, monitor, &mu)
	go multicastSender(ip_port, t_atualizacao, monitor, &mu)
	go atualizaMonitor(t_atualizacao, monitor, &mu)

	select {}
}

func multicastReceiver(
	ip_port string,
	monitor map[string]Disponibilidade,
	mu *sync.Mutex,
) {
	addr, err := net.ResolveUDPAddr("udp", ip_port)
	if err != nil {
		fmt.Println("Erro ao resolver o endereço UDP, erro:", err)
		return
	}

	conn, err := net.ListenMulticastUDP("udp", nil, addr)
	if err != nil {
		fmt.Println("Erro ao criar o socket multicast, erro: ", err)
		return
	}

	// desconecta quando terminar
	defer conn.Close()

	fmt.Println("Escutando multicast em: ", addr.String())

	buffer := make([]byte, 1024)

	for {
		// janela de espera de 100ms para pacotes
		conn.SetReadDeadline(time.Now().Add(100 * time.Millisecond))
		n, src, err := conn.ReadFromUDP(buffer)
		if err != nil {
			// proxima iteracao
			continue
		}

		// caso chegou pacote
		ip := src.IP.String()

		mu.Lock()

		disp, existe := monitor[ip]
		if existe {
			disp.Cont++
			monitor[ip] = disp
		} else {
			monitor[ip] = Disponibilidade{
				Cont: 1,
				Max:  0,
				Disp: 0,
			}
		}

		mu.Unlock()

		mensagem := string(buffer[:n])

		if mensagem == "" {
			continue
		}

		fmt.Printf("Recebido de %s: {%s}\n", src.IP.String(), mensagem)
	}
}

func multicastSender(
	ip_port string,
	t_atualizacao time.Duration,
	monitor map[string]Disponibilidade,
	mu *sync.Mutex,
) {
	addr, err := net.ResolveUDPAddr("udp", ip_port)
	if err != nil {
		fmt.Println("Erro ao resolver o endereço UDP: ", err)
		return
	}

	conn, err := net.DialUDP("udp", nil, addr)
	if err != nil {
		fmt.Println("Erro ao criar socket multicast: ", err)
		return
	}
	defer conn.Close()

	ticker := time.NewTicker(t_atualizacao)
	defer ticker.Stop()

	for range ticker.C {
		mu.Lock()

		var linhas []string
		for ip, disp := range monitor {
			linha := "IP: " + ip + ", Contador: " + strconv.Itoa(disp.Cont) + ", Disponibilidade: " + strconv.FormatFloat(disp.Disp, 'f', 2, 64) + "%"
			linhas = append(linhas, linha)
		}

		mensagem := strings.Join(linhas, "\n")

		mu.Unlock()

		_, err = conn.Write([]byte(mensagem))

		if err != nil {
			fmt.Println("Erro ao enviar multicast: ", err)
		}
	}
}

func atualizaMonitor(
	t_atualizacao time.Duration,
	monitor map[string]Disponibilidade,
	mu *sync.Mutex,
) {
	ticker := time.NewTicker(t_atualizacao)
	defer ticker.Stop()

	// ticker dispara a cada t_atualizacao
	for range ticker.C {
		mu.Lock()
		for i := range monitor {
			disp := monitor[i]

			if disp.Cont > disp.Max {
				disp.Max = disp.Cont
			}

			if disp.Max > 0 {
				disp.Disp = (float64(disp.Cont) / float64(disp.Max)) * 100
			} else {
				disp.Disp = 0
			}

			disp.Cont = 0

			monitor[i] = disp

		}
		mu.Unlock()
	}
}
