import au.com.bytecode.opencsv.CSVWriter;
import org.nlogo.core.LogoList;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.AbstractSequentialList;
import java.util.ArrayList;

public class Util {
    public static <T> ArrayList<T> logoListToArray(LogoList logoList) {
        AbstractSequentialList<Object> abstractList = logoList.toJava();
        ArrayList<T> arrayList = new ArrayList<>();
        for (Object o : abstractList) {
            arrayList.add((T) o);
        }
        return arrayList;
    }

    public static void arrayToCSV(String filePath) {
        File file = new File(filePath);
        try {
            // create FileWriter object with file as parameter
            FileWriter outputfile = new FileWriter(file);

            // create CSVWriter object filewriter object as parameter
            CSVWriter writer = new CSVWriter(outputfile);

            // adding header to csv
            String[] header = { "Name", "Class", "Marks" };
            writer.writeNext(header);

            // add data to csv
            String[] data1 = { "Aman", "10", "620" };
            writer.writeNext(data1);
            String[] data2 = { "Suraj", "10", "630" };
            writer.writeNext(data2);

            // closing writer connection
            writer.close();
        }
        catch (IOException e) {
            // TODO Auto-generated catch block
            System.err.println(e.getMessage());
        }
    }
}
