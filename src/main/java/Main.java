import ModelRunners.OpinionModelRunner;
import SimulationTools.Config.BigConfig;

// 100 simulations x 200 steps   = 86s
// 20 simulations x 5000 steps   = 182s
public class Main {
    public static void main(String[] args) {
        long start = System.nanoTime();

        BigConfig config = new BigConfig(50, 5, 1, false, false);
        OpinionModelRunner.getOpinionDistributionsCSV(
                "opinionDistributionsCSV", 200, 10, config);

        long end = System.nanoTime();
        long durationNs = end - start;
        double durationS = durationNs / 1_000_000_000.0;
        System.out.println("Execution time: " + durationS + " s");
    }
}