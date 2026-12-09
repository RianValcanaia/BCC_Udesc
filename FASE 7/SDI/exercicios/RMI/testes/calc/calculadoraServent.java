import java.rmi.RemoteException;

public class calculadoraServent implements calculadora {
    @Override 
    public int add(int a, int b) throws RemoteException{
        System.out.println("a: " + a + ", b: " + b);
        return a+b;
    }

    @Override 
    public int mult(int a, int b) throws RemoteException{
        System.out.println("a: " + a + ", b: " + b);
        return a*b;
    }
}

