import java.rmi.Naming;
import java.rmi.RemoteException;

public class Client {
    public static void main(String[] args) {
        String alunoHost = (args.length < 1) ? "localhost" : args[0];
        String turmaHost = (args.length < 2) ? "localhost" : args[1];
        String secretariaHost = (args.length < 3) ? "localhost" : args[2];

        try {
            AlunoService alunoService = (AlunoService) Naming.lookup("//" + alunoHost + ":7000/AlunoService");
            TurmaService turmaService = (TurmaService) Naming.lookup("//" + turmaHost + ":7010/TurmaService");
            SecretariaService secretariaService = (SecretariaService) Naming.lookup("//" + secretariaHost + ":7020/SecretariaService");

            // Cadastrando aluno de test
            System.out.println("== Cadastrando aluno de teste ==");
            Aluno novoAluno = new Aluno("Rian", "rian.teste@email.com", "111111");
            alunoService.cadastrarAluno(novoAluno);
            System.out.println("Aluno cadastrado: " + alunoService.consultarAluno("111111"));

            // Cadastrando turma de teste
            System.out.println("\n== Cadastrando turma de teste ==");
            String codigoTurma = "SDI-2026";
            turmaService.cadastrarTurma(new Turma(codigoTurma));
            System.out.println("Turma cadastrada: " + turmaService.consultarTurma(codigoTurma));

            // Listando alunos cadastrados
            System.out.println("\n== Listando alunos cadastrados ==");
            for (Aluno a : alunoService.listarAlunos()) {
                System.out.println(a);
            }

            // Listando turmas cadastradas
            System.out.println("\n== Listando turmas cadastradas ==");
            for (Turma t : turmaService.listarTurmas()) {
                System.out.println(t);
            }

            // Matriculando aluno na turma pela Secretaria
            System.out.println("\n== Matriculando aluno na turma via Secretaria ==");
            secretariaService.matricularAluno("111111", codigoTurma);
            System.out.println("Alunos na turma " + codigoTurma + ":");
            for (Aluno a : turmaService.listarAlunos(codigoTurma)) {
                System.out.println(a);
            }
        
            // Teste de erro de aluno inexistente
            System.out.println("\n== Testando matrícula com aluno inexistente (deve da erro!!!!) ==");
            try {
                secretariaService.matricularAluno("0000000", codigoTurma);
            } catch (RemoteException e) {
                System.out.println("Erro esperado: " + e.getMessage());
            }

            // Cancelando matricula via secretaria 
            System.out.println("\n== Cancelando matrícula via Secretaria ==");
            secretariaService.cancelarMatricula("111111", codigoTurma);
            System.out.println("Alunos na turma " + codigoTurma + " após cancelamento:");
            for (Aluno a : turmaService.listarAlunos(codigoTurma)) {
                System.out.println(a);
            }

            // Removendo dados de teste
            System.out.println("\n== Removendo dados de teste ==");
            alunoService.removerAluno("111111");
            turmaService.removerTurma(codigoTurma);
            System.out.println("Concluído.");

        } catch (RemoteException e) {
            System.out.println("Erro RemoteException main: " + e.getMessage());
            e.printStackTrace();
        } catch (Exception e) {
            System.out.println("Erro main: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
