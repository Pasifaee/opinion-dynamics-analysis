package SimulationTools;

import au.com.bytecode.opencsv.CSVWriter;
import org.nlogo.core.LogoList;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.AbstractSequentialList;
import java.util.ArrayList;
import java.util.List;

public class Util {
    public static <T> ArrayList<T> logoListToArray(LogoList logoList) {
        AbstractSequentialList<Object> abstractList = logoList.toJava();
        ArrayList<T> arrayList = new ArrayList<>();
        for (Object o : abstractList) {
            arrayList.add((T) o);
        }
        return arrayList;
    }

// Write a matrix (2D array) of data into a CSV file.
    public static <T> void matrixToCSV(String filePath, List<T>[] matrix) {
        File file = new File(filePath);
        try {
            FileWriter outputfile = new FileWriter(file);
            CSVWriter writer = new CSVWriter(outputfile);

            int matrixColNum = matrix[0].size();
            for (List<T> ts : matrix) {
                String[] strRow = new String[matrixColNum];
                for (int i = 0; i < matrixColNum; i++) {
                    strRow[i] = ts.get(i).toString();
                }
                writer.writeNext(strRow);
            }
            writer.close();
        }
        catch (IOException e) {
            System.err.println(e.getMessage());
        }
    }
}
