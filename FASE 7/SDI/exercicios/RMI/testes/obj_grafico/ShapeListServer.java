import java.rmi.Naming;
import java.rmi.registry.LocateRegistry;
import java.rmi.server.UnicastRemoteObject;

/*
    O servidor consiste em um método main e uma classe servente para
    implementar cada uma de suas interfaces remotas. Explicação p.221 Couloris
*/

public class ShapeListServer {
    public static void main(String[] args) {
        /*
        O método main de um servidor precisa criar um gerenciador de segurança para
        permitir que a linguagem Java aplique a proteção apropriada ao servidor RMI.
        É fornecido um gerenciador de segurança padrão, chamado RMISecurityManager. 
        Ele protege os recursos locais para garantir que as classes carregadas a partir 
        de sites remotos não possam ter qualquer efeito sobre recursos como, por 
        exemplo, arquivos; contudo, ele difere do gerenciador de segurança Java 
        padrão, pois permite que o programa forneça seu próprio carregador de classe
        e use reflexão. Se um servidor RMI não configurar nenhum gerenciador de 
        segurança, os proxies e as classes só poderão ser carregados a partir do
        caminho de classe local. O objetivo é proteger o programa do código que 
        é carregado por download como resultado das invocações a métodos remotos.

        VER pagina 222 para ver se é realmente necessário, retirado aqui pq diz que
        está depreciado. Além disso, RMISecurityManager foi removido nas versões
        recentes do Java (não existe mais a partir do JDK 17), então nem compilaria.
        
        System.setSecurityManager(new RMISecurityManager());
        */
        try{
            // cria uma instancia ShapeListServant
            ShapeList aShapeList = new ShapeListServent();

            /*
                torna esse objeto disponivel para o runtime da RMI sendo assim disponivel
                para receber invocacoes exportObjetct especifica a porta TCP a ser usada
                para receber invocacoes, '0' significa que uma porta anônima será usada
                (uma gerada pelo runTime). Usar UnicastRemoteObject garante que o
                objeto  resultante durará somente enquanto o processo no qual é criado
                exitir, podemos tornálo um objeto Activale (que dura além da intância
                do servidor).
            */
            ShapeList stub = (ShapeList) UnicastRemoteObject.exportObject(aShapeList, 0);

            // cria o RMIregistry embutido no próprio processo servidor na porta padrão (1099),
            // assim não é preciso rodar o comando rmiregistry separadamente
            LocateRegistry.createRegistry(1099);

            // vincula o objeto remoto a um nome no RMIregistry
            Naming.rebind("//localhost/ShapeList", stub);
            System.out.println("ShapeList server inicializado.");
        }catch(Exception e){
            System.out.println("Erro ShapeList server main: " + e.getMessage());
            e.printStackTrace();
        }
    }
    
}
