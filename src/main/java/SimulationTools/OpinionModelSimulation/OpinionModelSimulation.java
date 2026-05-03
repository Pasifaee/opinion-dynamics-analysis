package SimulationTools.OpinionModelSimulation;

import SimulationTools.Util;
import org.nlogo.core.LogoList;
import org.nlogo.headless.HeadlessWorkspace;

import java.io.IOException;
import java.util.List;

public abstract class OpinionModelSimulation {
    private final HeadlessWorkspace workspace;
    private boolean ENDED = false;

    public OpinionModelSimulation(String pathToModel) throws IOException {
        this.workspace = HeadlessWorkspace.newInstance();
        this.workspace.open(pathToModel);
//        this.config = config;
    }

    public abstract boolean checkConfig();

    protected abstract void setInitialConditions();

    protected HeadlessWorkspace getWorkspace() {
        return this.workspace;
    }
    
    protected void checkIfStillRunning() {
        if (ENDED) {
            throw new RuntimeException("Cannot use a simulation that already ended. This simulation was already used.");
        }
    }

    public void setup() {
        checkIfStillRunning();
        setInitialConditions();
        workspace.command("setup");
    }

    public void step() {
        checkIfStillRunning();
        workspace.command("go");
    }

    public void step(int n) {
        checkIfStillRunning();
        workspace.command("repeat " + n + " [go]");
    }

    public void end() throws InterruptedException {
        checkIfStillRunning();
        workspace.dispose();
        ENDED = true;
    }

    public List<Double> getOpinionDistribution() {
        checkIfStillRunning();
        return Util.logoListToArray((LogoList) getWorkspace().report("calculate-percentages \"opinion\""));
    }
}
