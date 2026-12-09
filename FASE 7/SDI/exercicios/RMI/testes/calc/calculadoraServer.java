import java.rmi.Naming;
import java.rmi.registry.LocateRegistry;
import java.rmi.server.UnicastRemoteObject;

public class calculadoraServer  {
    public static void main(String[] args) {
        try {
            calculadoraServent s_calc = new calculadoraServent();
            
            // usando porta 6667 para export em outro container
            calculadora stub = (calculadora) UnicastRemoteObject.exportObject(s_calc, 6667);

            LocateRegistry.createRegistry(6666);

            Naming.rebind("//localhost:6666/calculadora", stub);

            System.out.println("Calculadora Server Iniciado em localhhost:6666/calculadora");
            
        } catch (Exception e) {
            System.out.println("Erro server main: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
