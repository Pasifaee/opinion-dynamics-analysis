import SimulationTools.OpinionModelSimulation.BigModelSimulation;
import SimulationTools.Config.BigConfig;
import SimulationTools.Config.SmallConfig;
import SimulationTools.OpinionModelSimulation.OpinionModelSimulation;
import SimulationTools.OpinionModelSimulation.SmallModelSimulation;
import org.junit.jupiter.api.Test;

import java.io.IOException;

import static org.junit.jupiter.api.Assertions.assertTrue;

class SimulationTest {

    final SmallConfig config = new SmallConfig(40, 2);

    @Test
    void setInitialConditions() throws IOException, InterruptedException {
        OpinionModelSimulation[] simulations = {
                new SmallModelSimulation(new SmallConfig()),
                new SmallModelSimulation(config),
                new BigModelSimulation(new BigConfig()),
                new BigModelSimulation(new BigConfig(config)),
                new BigModelSimulation(new BigConfig(config, 0.45, true))
        };

        for (OpinionModelSimulation s : simulations) {
            s.setup();
            assertTrue(s.checkConfig());
            s.step(50);
            assertTrue(s.checkConfig());
            s.step(150);
            assertTrue(s.checkConfig());
            s.end();
        }
    }
}
