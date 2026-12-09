import java.rmi.RemoteException;

/*
    ShapeServert é o objeto que implementa a lógica do shape
*/

public class ShapeServent implements Shape {

    private GraphicalObject state;
    private int version;

    public ShapeServent(GraphicalObject g, int version) {
        this.state = g;
        this.version = version;
    }

    @Override
    public int getVersion() throws RemoteException {
        return version;
    }

    @Override
    public GraphicalObject getAllState() throws RemoteException {
        return state;
    }
}