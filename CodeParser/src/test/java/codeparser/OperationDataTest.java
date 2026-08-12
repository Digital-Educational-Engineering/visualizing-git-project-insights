package codeparser;
 
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
 
public class OperationDataTest {
 
    @Test
    public void testOperationData() {
        OperationData data = new OperationData(
                "c123", "src/Test.java", "Update", "Method",
                "10", "15", "10", "16",
                "old/path", "new/path"
        );
        assertNotNull(data);
    }
}
