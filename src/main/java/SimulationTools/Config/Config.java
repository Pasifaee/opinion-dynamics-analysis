package SimulationTools.Config;

import SimulationTools.OpinionModelSimulation.OpinionModelSimulation;

import java.io.IOException;
import java.util.List;

public interface Config {
    List<String> valuesToString();

    OpinionModelSimulation buildSimulation() throws IOException;
}
