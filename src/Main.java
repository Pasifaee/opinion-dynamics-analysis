import org.nlogo.headless.HeadlessWorkspace;
import org.nlogo.core.LogoList;

import java.util.AbstractSequentialList;
import java.util.ArrayList;
import java.util.List;

public class Main {
    public static void main(String[] args) throws Exception {
        int n = 100;
        List<Double>[] opinionDistributions = (List<Double>[]) new ArrayList[n];
        for (int i = 0; i < n; i++) {
            if (i % 10 == 0) {
                System.out.println(i + " steps completed");
            }
            HeadlessWorkspace workspace = HeadlessWorkspace.newInstance();
            workspace.open("models/opinion-dynamics-3.nlogo");

            List<Double> opinionDistribution = new ArrayList<>();
            workspace.command("setup");
            workspace.command("repeat 200 [ go ]");
            opinionDistributions[i] = logoListToArray((LogoList) workspace.report("calculate-percentages \"opinion\""));
            workspace.dispose();
        }

        System.out.println(opinionDistributions[0]);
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