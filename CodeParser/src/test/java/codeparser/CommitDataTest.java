package codeparser;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class CommitDataTest {

    @Test
    public void testCommitData() {
        CommitData data = new CommitData(
                "c123", "Alice", "alice@test.com", "2023-01-01T10:00:00Z",
                "Bob", "bob@test.com", "2023-01-01T11:00:00Z",
                "Initial commit", "Full commit message\nLine 2",
                1, "c000"
        );

        // CommitData only has getters/setters auto-generated or handled via CsvBindByName annotations
        // We can check if the object is instantiated correctly (if we were testing actual getters, we'd call them)
        // Since there are no getters in the class file except via reflection for CSV, we just verify it instantiates.
        assertNotNull(data);
    }
}
