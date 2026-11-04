import ModelRunners.OpinionModelRunner;
import SimulationTools.Config.BigConfig;

// 100 simulations x 200 steps   = 86s
// 20 simulations x 5000 steps   = 182s
public class Main {
    public static int NUM_STEPS = 2000;

    public static void main(String[] args) {
        long start = System.nanoTime();

        int[][] numAgentsVnumSimulationsSet = {{40,50}, {100,25}, {250,10}};
        int[] avgConnectionsSet = {2, 5, 10};
        double[] acceptanceLevelSet = {0.2, 0.5, 0.8};
        boolean[] confirmationBiasSet = {false, true};

        System.out.println("STARTING SIMULATIONS...\n");
        for(int[] numAgentsVnumSimulations : numAgentsVnumSimulationsSet) {
            int numAgents = numAgentsVnumSimulations[0];
            int numSimulations = numAgentsVnumSimulations[1];
            System.out.println("************\n...WITH numAgents = " + numAgents + "\n************\n");
            for (int avgConnections : avgConnectionsSet) {
                for (double acceptanceLevel : acceptanceLevelSet) {
                    for (boolean confirmationBias : confirmationBiasSet) {
                        long startBatch = System.nanoTime();

                        // Running the model.
                        OpinionModelRunner.getOpinionDistributionsCSV(
                                "opinionDistributionsCSV", NUM_STEPS, numSimulations,
                                new BigConfig(numAgents, avgConnections, acceptanceLevel, confirmationBias, false));

                        long endBatch = System.nanoTime();
                        long batchTimeNs = endBatch - startBatch;
                        double batchTimeM = batchTimeNs / 1_000_000_000.0 / 60;
                        long elapsedTimeNs = endBatch - start;
                        double elapsedTimeM = elapsedTimeNs / 1_000_000_000.0 / 60;
                        System.out.println("numAgents=" + numAgents + ", avgConnections=" + avgConnections +
                                ", acceptanceLevel=" + acceptanceLevel + ", confirmationBias=" + confirmationBias);
                        System.out.println("-- elapsed time: " + elapsedTimeM + "min" + "\t-- batch time: " + batchTimeM + "min");
                    }
                }
            }
        }
        System.out.println("\n\n");

        long end = System.nanoTime();
        long durationNs = end - start;
        double durationM = durationNs / 1_000_000_000.0 / 60;
        System.out.println("*** Execution time: " + durationM + " min ***");
    }
}