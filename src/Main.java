import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public class Main {
    private static final int NUM_STEPS = 1;

    public static void main(String[] args) {
        List<Double>[] opinionDistributions = getOpinionDistributions(5);
        Util.matrixToCSV("collectedData/oppinion_distributions.csv", opinionDistributions);
        System.out.println("finished?");
    }

    private static List<Double>[] getOpinionDistributions(int howMany) {
        List<Double>[] opinionDistributions = (List<Double>[]) new ArrayList[howMany];
        for (int i = 0; i < howMany; i++) {
            if (i % 10 == 0) {
                System.out.println(i + " steps completed");
            }
            try {
                Simulation simulation = new Simulation();
                simulation.run(NUM_STEPS);
                opinionDistributions[i] = simulation.getOpinionDistribution();
                simulation.end();
            } catch (Exception e) {
                System.err.println(e.getMessage());
            }
        }

        return opinionDistributions;
    }
}