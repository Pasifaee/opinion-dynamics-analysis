package SimulationTools.Config;

import SimulationTools.OpinionModelSimulation.BigModelSimulation;
import SimulationTools.OpinionModelSimulation.OpinionModelSimulation;
import SimulationTools.OpinionModelSimulation.SmallModelSimulation;

import java.io.IOException;
import java.util.List;

public record SmallConfig(int numAgents, int avgConnections) implements Config {
    public SmallConfig {
        if (numAgents < 0 || numAgents > 100) {
            throw new IllegalArgumentException("Number of agents must be between 0 and 100.");
        }
        if (avgConnections < 0 || avgConnections > 10) {
            throw new IllegalArgumentException("Average connections must be between 0 and 10.");
        }
    }

    public SmallConfig() {
        this(50, 5);
    }

    public SmallConfig(int numAgents) {
        this(numAgents, 5);
    }

    @Override
    public List<String> valuesToString() {
        return List.of(String.valueOf(this.numAgents()), String.valueOf(this.avgConnections()));
    }

    @Override
    public OpinionModelSimulation buildSimulation() throws IOException {
        return new SmallModelSimulation(this);
    }
}