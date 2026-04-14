package SimulationTools.Config;

public record SmallConfig(int numAgents, int avgConnections) {
    public SmallConfig() {
        this(50, 5);
    }

    public SmallConfig(int numAgents) {
        this(numAgents, 5);
    }
}