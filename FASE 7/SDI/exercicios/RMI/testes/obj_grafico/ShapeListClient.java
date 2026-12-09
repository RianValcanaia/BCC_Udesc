import java.rmi.Naming;
import java.rmi.RemoteException;
import java.util.Vector;

public class ShapeListClient {
    public static void main(String[] args) {
        // System.setSecurityManager(new SecurityManager());
        String host = (args.length < 1)? "localhost" : args[0];

        try {
            // pesquisa referencia de objeto remoto usando lookup 
            ShapeList aShapeList = (ShapeList) Naming.lookup("//" + host + "/ShapeList");

            // cria um shape de retorno de teste
            GraphicalObject g = new GraphicalObject(10,20);
            Shape novo = aShapeList.newShape(g);
            System.out.println("Shape criando " + novo.getAllState() + "(versao " + novo.getVersion() + ")");

            //invoca o metodo allShapes no objeto remoto e recebe um vetor de referencia de objeto remoto
            Vector<Shape> sList = aShapeList.allShapes();
            System.out.println("Numero de shapes no servidor: " + sList.size());

            for (Shape s : sList){
                System.out.println(" - " + s.getAllState() + "(versao " + s.getVersion() + ")");
            }
        } catch (RemoteException e) {
            System.out.println("Erro RemoteExecption ShapeListClient main: " + e.getMessage());
            e.getStackTrace();
        }catch(Exception e){
            System.out.println("Erro ShapeListClient main: " + e.getMessage());
        }
    }
}
