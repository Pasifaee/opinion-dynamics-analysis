package SimulationTools;

import SimulationTools.Config.BigConfig;
import SimulationTools.Config.SmallConfig;
import org.nlogo.core.LogoList;

import java.io.IOException;
import java.util.List;

public class BigModelSimulation extends Simulation {
    private final BigConfig config;

    public BigModelSimulation(BigConfig config) throws IOException {
        super("models/Model 5-experiment 9.nlogo");
        this.config = config;
    }

    public void setInitialConditions() {
        checkIfStillRunning();
        super.getWorkspace().command("set num-agents " + config.numAgents());
        super.getWorkspace().command("set avg-connections " + config.avgConnections());
        super.getWorkspace().command("set acceptance " + config.acceptanceLevel());
        super.getWorkspace().command("set influencer? " + (config.includeInfluencer() ? "true" : "false"));
        super.getWorkspace().command("set confirmation-bias? "
                + (config.includeConfirmationBias() ? "true" : "false"));
    }

    public List<Double> getOpinionDistribution() {
        checkIfStillRunning();
        return Util.logoListToArray((LogoList) getWorkspace().report("calculate-percentages \"opinion\""));
    }
}
