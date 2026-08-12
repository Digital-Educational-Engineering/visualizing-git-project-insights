package codeparser;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class LineDiffDataTest {

    @Test
    public void testLineDiffData() {
        LineDiffData data = new LineDiffData("c123", "src/Test.java", 10, 5);
        assertNotNull(data);
    }
}
