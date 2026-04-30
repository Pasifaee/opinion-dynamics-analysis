package SimulationTools;

import SimulationTools.Config.SmallConfig;
import org.nlogo.core.LogoList;

import java.io.IOException;
import java.util.List;

public class SmallModelSimulation extends Simulation {
    private final SmallConfig config;

    public SmallModelSimulation(SmallConfig config) throws IOException {
        super("models/Model 1-experiment 4.nlogo");
        this.config = config;
    }

    @Override
    protected void setInitialConditions() {
        checkIfStillRunning();
        super.getWorkspace().command("set num-agents " + config.numAgents());
        super.getWorkspace().command("set avg-connections " + config.avgConnections());
    }

    public SmallConfig getConfig() {
        return config;
    }

    @Override
    public boolean checkConfig() {
        boolean checkResult = ((double) getWorkspace().report("num-agents") == config.numAgents());
        checkResult &= ((double) getWorkspace().report("avg-connections") == config.avgConnections());
        return checkResult;
    }

    public List<Double> getOpinionDistribution() {
        checkIfStillRunning();
        return Util.logoListToArray((LogoList) getWorkspace().report("calculate-percentages \"opinion\""));
    }
}
