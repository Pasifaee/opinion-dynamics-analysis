import java.util.ArrayList;
import java.util.List;

public class Main {
    private static final int NUM_STEPS = 1;

    public static void main(String[] args) throws Exception {
        int n = 100;
        List<Double>[] opinionDistributions = (List<Double>[]) new ArrayList[n];
        for (int i = 0; i < n; i++) {
            if (i % 10 == 0) {
                System.out.println(i + " steps completed");
            }

            Simulation simulation = new Simulation();
            simulation.run(NUM_STEPS);
            opinionDistributions[i] = simulation.getOpinionDistribution();
        }

        System.out.println(opinionDistributions[0]);
    }
}