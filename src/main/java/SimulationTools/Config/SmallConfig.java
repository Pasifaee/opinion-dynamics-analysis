package SimulationTools.Config;

public record SmallConfig(int numAgents, int avgConnections) {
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
}