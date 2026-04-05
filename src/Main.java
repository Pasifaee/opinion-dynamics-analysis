import org.nlogo.headless.HeadlessWorkspace;

public class Main {
    public static void main(String[] args) throws Exception {
        HeadlessWorkspace workspace = HeadlessWorkspace.newInstance();
        workspace.open("models/opinion-dynamics-3.nlogo");

        workspace.command("setup");
        workspace.command("repeat 10 [ go ]");
        System.out.println(workspace.report("count turtles"));

        workspace.dispose();
    }
}