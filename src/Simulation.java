import org.nlogo.core.LogoList;
import org.nlogo.headless.HeadlessWorkspace;

import java.io.IOException;
import java.util.List;

public class Simulation {
    private final HeadlessWorkspace workspace;
    private boolean ENDED = false;

    public Simulation() throws IOException {
        workspace = HeadlessWorkspace.newInstance();
        workspace.open("models/opinion-dynamics-3.nlogo");
    }

    private void checkIfStillRunning() {
        if (ENDED) {
            throw new RuntimeException("Cannot use a simulation that already ended.");
        }
    }

    public void setup() {
        checkIfStillRunning();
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

    public void run(int steps) {
        checkIfStillRunning();
        setup();
        step(steps);
    }

    public void end() throws InterruptedException {
        checkIfStillRunning();
        workspace.dispose();
        ENDED = true;
    }

    public List<Double> getOpinionDistribution() {
        checkIfStillRunning();
        return Util.logoListToArray((LogoList) workspace.report("calculate-percentages \"opinion\""));
    }


}
