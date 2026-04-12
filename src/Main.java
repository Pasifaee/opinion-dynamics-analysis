import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public class Main {
    private static final int NUM_STEPS = 1;

    public static void main(String[] args) throws Exception {
        Util.arrayToCSV("collectedData/oppinion_distributions.csv");
        // List<Double>[] opinionDistributions = getOpinionDistributions(100);
    }

    private static List<Double>[] getOpinionDistributions(int howMany) throws IOException {
        List<Double>[] opinionDistributions = (List<Double>[]) new ArrayList[howMany];
        for (int i = 0; i < howMany; i++) {
            if (i % 10 == 0) {
                System.out.println(i + " steps completed");
            }

            Simulation simulation = new Simulation();
            simulation.run(NUM_STEPS);
            opinionDistributions[i] = simulation.getOpinionDistribution();
        }

        return opinionDistributions;
    }
}