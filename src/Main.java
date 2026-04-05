import org.nlogo.headless.HeadlessWorkspace;
import org.nlogo.core.LogoList;

import java.util.AbstractSequentialList;
import java.util.ArrayList;
import java.util.List;

public class Main {
    public static void main(String[] args) throws Exception {
        HeadlessWorkspace workspace = HeadlessWorkspace.newInstance();
        workspace.open("models/opinion-dynamics-3.nlogo");

        workspace.command("setup");
        workspace.command("repeat 200 [ go ]");

        List<Double> opinionDistribution = logoListToArray((LogoList) workspace.report("calculate-percentages \"opinion\""));
        workspace.dispose();
    }

    private static <T> ArrayList<T> logoListToArray(LogoList logoList) {
        AbstractSequentialList<Object> abstractList = logoList.toJava();
        ArrayList<T> arrayList = new ArrayList<>();
        for (Object o : abstractList) {
            arrayList.add((T) o);
        }
        return arrayList;
    }
}