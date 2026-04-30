package SimulationTools;

import org.nlogo.headless.HeadlessWorkspace;

import java.io.IOException;

public abstract class Simulation {
    private final HeadlessWorkspace workspace;
    private boolean ENDED = false;

    public Simulation(String pathToModel) throws IOException {
        this.workspace = HeadlessWorkspace.newInstance();
        this.workspace.open(pathToModel);
    }

    protected HeadlessWorkspace getWorkspace() {
        return this.workspace;
    }

    protected void checkIfStillRunning() {
        if (ENDED) {
            throw new RuntimeException("Cannot use a simulation that already ended. This simulation was already used.");
        }
    }

    public abstract boolean checkConfig();

    protected abstract void setInitialConditions();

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
}
