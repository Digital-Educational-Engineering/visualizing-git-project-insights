package codeparser;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

public class MainTest {

    @TempDir
    Path tempDir;

    @Test
    public void testMainWithNonExistentDir() {
        String nonExistentPath = tempDir.resolve("non_existent_folder").toString();
        
        ByteArrayOutputStream errStream = new ByteArrayOutputStream();
        PrintStream originalErr = System.err;
        System.setErr(new PrintStream(errStream));
        
        try {
            Main.main(new String[]{nonExistentPath});
            String errOutput = errStream.toString();
            assertTrue(errOutput.contains("Directory does not exist"));
        } finally {
            System.setErr(originalErr);
        }
    }

    @Test
    public void testMainWithEmptyDir() {
        String emptyPath = tempDir.toString();
        
        ByteArrayOutputStream outStream = new ByteArrayOutputStream();
        PrintStream originalOut = System.out;
        System.setOut(new PrintStream(outStream));
        
        try {
            Main.main(new String[]{emptyPath});
            String outOutput = outStream.toString();
            assertTrue(outOutput.contains("No year directories found"));
        } finally {
            System.setOut(originalOut);
        }
    }
}
