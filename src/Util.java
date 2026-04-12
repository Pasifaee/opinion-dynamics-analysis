import org.nlogo.core.LogoList;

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
}
