package ModelRunners;

import SimulationTools.*;
import SimulationTools.Config.Config;
import SimulationTools.OpinionModelSimulation.OpinionModelSimulation;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.IntStream;

public final class OpinionModelRunner {
    private static String opinionDistributionFileName(Config config) {
        return String.join("-", config.valuesToString()) + ".csv";
    }

    /// Gets opinion distributions from running multiple simulations and writes them into a CSV file specified with
    /// 'folderPath'.
    public static void getOpinionDistributionsCSV(String folderPath, int numSteps, int numSimulations, Config config) {
        String filePath = folderPath + "/" + opinionDistributionFileName(config);
        List<List<Double>> opinionDistributions = new ArrayList<>();
        System.out.println("Starting simulations...");
        IntStream.range(0, numSimulations).forEach(i -> {
            try {
                OpinionModelSimulation simulation = config.buildSimulation();
                simulation.setup();
                simulation.step(numSteps);
                opinionDistributions.add(simulation.getOpinionDistribution());
                simulation.end();
            } catch (Exception e) {
                System.err.println("Running simulation " + i + " failed with message: " + e.getMessage());
            }
        });
        Util.matrixToCSV(filePath, opinionDistributions);
    }
}
