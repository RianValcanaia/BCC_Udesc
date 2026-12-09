import java.rmi.Naming;
import java.rmi.RemoteException;
import java.util.Scanner;

public class calculadoraClient {
    public static void main(String[] args) {
        String host = (args.length <1)? "localhost" : args[0];

        try {
            calculadora calc = (calculadora) Naming.lookup("//" + host + ":6666/calculadora");

            Scanner in = new Scanner(System.in);

            System.out.print("\ta: ");
            int a = in.nextInt();
            System.out.print("\tb: ");
            int b = in.nextInt();
            
            in.close();

            System.out.println("Soma: " + a + " + " + b + " = " + calc.add(a, b));
            System.out.println("Multiplicacao: " + a + " x " + b + " = " + calc.mult(a, b));

        } catch (RemoteException e) {
            System.out.println("Erro RemoteExecption main: " + e.getMessage());
            e.printStackTrace();
        }catch(Exception e){
            System.out.println("Erro main: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
