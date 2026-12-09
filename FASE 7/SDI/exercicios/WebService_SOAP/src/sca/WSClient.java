package sca;

import java.net.MalformedURLException;
import java.net.URI;
import java.net.URL;
import javax.xml.namespace.QName;
import javax.xml.ws.BindingProvider;
import javax.xml.ws.Service;
import javax.xml.ws.soap.SOAPFaultException;

public class WSClient {
    public static void main(String[] args) { 
        String urlServico = (args.length < 1) ? "http://127.0.0.1:9876/WSSCA" : args[0];

        try {
            URL url = URI.create(urlServico + "?wsdl").toURL();
            QName qname = new QName("http://sca/", "WSSCAService");

            Service service = Service.create(url, qname);

            WSSCA server = service.getPort(WSSCA.class);

            // System.out.println("\n== Removendo todos alunos cadastrados ==");
            // for (Aluno a : server.listarAlunos()) {
            //     server.removerAluno(a.getMatricula());
            // }

            // System.out.println("\n== Removendo todas as turmas cadastradas ==");
            // for (Turma t : server.listarTurmas()) {
            //     server.removerTurma(t.getCodigo());
            // }

            // System.err.println("\n== Cadastrando alunos ==");
            // for (int i = 0; i < 20; i++){
            //     String matricula = "000" + String.format("%02d", i);
            //     server.cadastrarAluno(new Aluno("eu_aqui_de_novo", "eu_aqui_de_novo@email.com", matricula));
            // }

            // Listando alunos cadastrados
            System.out.println("\n== Listando alunos cadastrados ==");
            for (Aluno a : server.listarAlunos()) {
                System.out.println(a);
            }

            System.out.println("Concluído.");

        } catch (Exception e) {
            System.out.println("Erro WSClient main: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
