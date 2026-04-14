import SimulationTools.Config.SmallConfig;
import SimulationTools.SmallModelSimulation;
import SimulationTools.Util;

import java.util.ArrayList;
import java.util.List;

// 100 simulations x 200 steps   = 86s
// 20 simulations x 5000 steps   = 182s
public class Main {
    private static final int NUM_STEPS = 200;
    private static final int NUM_SIMULATIONS = 10;

    public static void main(String[] args) {
        long start = System.nanoTime();

        List<Double>[] opinionDistributions = getOpinionDistributions(NUM_SIMULATIONS);
        Util.matrixToCSV("collectedData/opinion_distributions.csv", opinionDistributions);

        long end = System.nanoTime();
        long durationNs = end - start;
        double durationS = durationNs / 1_000_000_000.0;
        System.out.println("Execution time: " + durationS + " s");
    }

    private static List<Double>[] getOpinionDistributions(int numSimulations) {
        List<Double>[] opinionDistributions = (List<Double>[]) new ArrayList[numSimulations];
        System.out.println("Starting simulations...");
        for (int i = 0; i < numSimulations; i++) {
            if ((i + 1) % 10 == 0) {
                System.out.println((i + 1) + " simulations completed");
            }
            try {
                SmallConfig defaultConfig = new SmallConfig();
                SmallModelSimulation simulation = new SmallModelSimulation(defaultConfig);
                simulation.setInitialConditions();
                simulation.setup();
                simulation.step(NUM_STEPS);
                opinionDistributions[i] = simulation.getOpinionDistribution();
                simulation.end();
            } catch (Exception e) {
                System.err.println(e.getMessage());
            }
        }

        return opinionDistributions;
    }
}