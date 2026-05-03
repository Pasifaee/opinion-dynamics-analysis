package SimulationTools.Config;

import SimulationTools.OpinionModelSimulation.BigModelSimulation;
import SimulationTools.OpinionModelSimulation.OpinionModelSimulation;

import java.io.IOException;
import java.util.List;

public record BigConfig(int numAgents, int avgConnections, double acceptanceLevel, boolean includeConfirmationBias,
                        boolean includeInfluencer) implements Config {
    public BigConfig {
        if (numAgents < 0 || numAgents > 100) {
            throw new IllegalArgumentException("Number of agents must be between 0 and 100.");
        }
        if (avgConnections < 0 || avgConnections > 10) {
            throw new IllegalArgumentException("Average connections must be between 0 and 10.");
        }
        if (acceptanceLevel < 0 || acceptanceLevel > 1) {
            throw new IllegalArgumentException("Acceptance level must be between 0.0 and 1.0");
        }
    }

    public BigConfig() {
        this(100, 5, 0.6, false, false);
    }

    public BigConfig(int numAgents) {
        this(numAgents, 5,  0.6, false, false);
    }

    public BigConfig(int numAgents, int avgConnections) {
        this(numAgents, avgConnections, 0.6, false, false);
    }

    public BigConfig(int numAgents, int avgConnections, double acceptanceLevel) {
        this(numAgents, avgConnections, acceptanceLevel, false, false);
    }

    public BigConfig(int numAgents, int avgConnections, double acceptanceLevel, boolean includeConfirmationBias) {
        this(numAgents, avgConnections, acceptanceLevel, includeConfirmationBias, false);
    }

    public BigConfig(SmallConfig smallConfig) {
        this(smallConfig.numAgents(), smallConfig.avgConnections());
    }

    public BigConfig(SmallConfig smallConfig, double acceptanceLevel) {
        this(smallConfig.numAgents(), smallConfig.avgConnections(), acceptanceLevel);
    }

    public BigConfig(SmallConfig smallConfig, double acceptanceLevel, boolean includeConfirmationBias) {
        this(smallConfig.numAgents(), smallConfig.avgConnections(), acceptanceLevel, includeConfirmationBias);
    }

    public BigConfig(SmallConfig smallConfig, double acceptanceLevel, boolean includeConfirmationBias, boolean includeInfluencer) {
        this(smallConfig.numAgents(), smallConfig.avgConnections(), acceptanceLevel, includeConfirmationBias, includeInfluencer);
    }

    @Override
    public List<String> valuesToString() {
        return List.of(String.valueOf(this.numAgents()), String.valueOf(this.avgConnections()),
                String.valueOf(this.acceptanceLevel()), String.valueOf(this.includeConfirmationBias()),
                String.valueOf(this.includeInfluencer()));
    }

    @Override
    public OpinionModelSimulation buildSimulation() throws IOException {
        return new BigModelSimulation(this);
    }
}