package SimulationTools.OpinionModelSimulation;

import SimulationTools.Config.SmallConfig;

import java.io.IOException;

public class SmallModelSimulation extends OpinionModelSimulation {
    private final SmallConfig config;

    public SmallModelSimulation(SmallConfig config) throws IOException {
        super("models/Model 1-experiment 4.nlogo");
        this.config = config;
    }

    @Override
    public boolean checkConfig() {
        boolean checkResult = ((double) getWorkspace().report("num-agents") == config.numAgents());
        checkResult &= ((double) getWorkspace().report("avg-connections") == config.avgConnections());
        return checkResult;
    }

    @Override
    protected void setInitialConditions() {
        checkIfStillRunning();
        super.getWorkspace().command("set num-agents " + config.numAgents());
        super.getWorkspace().command("set avg-connections " + config.avgConnections());
    }
}
