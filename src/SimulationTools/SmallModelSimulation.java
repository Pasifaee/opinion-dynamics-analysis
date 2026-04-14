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

    public void setInitialConditions() {
        checkIfStillRunning();
        super.getWorkspace().command("set num-agents " + config.numAgents());
        super.getWorkspace().command("set avg-connections " + config.avgConnections());
    }

    public List<Double> getOpinionDistribution() {
        checkIfStillRunning();
        return Util.logoListToArray((LogoList) getWorkspace().report("calculate-percentages \"opinion\""));
    }

}
