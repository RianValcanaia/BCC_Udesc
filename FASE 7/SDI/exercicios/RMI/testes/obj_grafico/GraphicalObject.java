import java.io.Serializable;

// Como não é remoto precisa do Serializable 
public class GraphicalObject implements Serializable {

    private int x;
    private int y;

    public GraphicalObject(int x, int y) {
        this.x = x;
        this.y = y;
    }

    public int getX() {
        return x;
    }

    public int getY() {
        return y;
    }

    @Override
    public String toString() {
        return "GraphicalObject{x=" + x + ", y=" + y + "}";
    }
}