import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;
import java.util.Vector;

public class ShapeListServent implements ShapeList {
    private Vector<Shape> theList;
    private int version;

    public ShapeListServent(){
        theList = new Vector<Shape>();
        version = 0;
    }
    /*
        permite que o cliente solicite a criacao de um servente, usa o construtor
        ShapeServent que cria um novo servente contendo o objeto GraphicalObject
        e o numero de versao passados como argumentos

    */
    public Shape newShape (GraphicalObject g) throws RemoteException {
        version++;
        ShapeServent servent = new ShapeServent(g, version);
        Shape s = (Shape) UnicastRemoteObject.exportObject(servent, 0);
        theList.addElement(s);
        return s;
    }

    public Vector<Shape> allShapes(){
        return theList;
    }

    public int getVersion(){
        return this.version;
    }
}
