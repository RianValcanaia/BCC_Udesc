import java.rmi.Remote;
import java.rmi.RemoteException;

public interface calculadora extends Remote{
    public int add (int a, int b) throws RemoteException;

    public int mult (int a, int b ) throws RemoteException;
}
