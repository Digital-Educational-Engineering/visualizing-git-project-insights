package codeparser;

import org.junit.jupiter.api.Test;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

public class JavaASTUtilTest {

    @Test
    public void testEquivalentStrings() {
        String left = "class A { void foo() { int x = 1; } }";
        String right = "class A { void foo() { int x = 1; } }";
        
        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        assertTrue(diffs.isEmpty(), "Equivalent strings should have no diffs");
    }

    @Test
    public void testFormattingOnlyChanges() {
        String left = "class A { void foo() { int x = 1; } }";
        String right = "class A {\n  void foo() {\n    int x = 1;\n  }\n}";
        
        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        assertTrue(diffs.isEmpty(), "Formatting only changes should have no AST diffs");
    }

    @Test
    public void testAddedMethod() {
        String left = "class A { }";
        String right = "class A { void foo() {} }";
        
        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        assertFalse(diffs.isEmpty(), "Adding a method should produce AST operations");
        assertTrue(diffs.stream().anyMatch(op -> op.toString().contains("InsertOperation")), "Should contain InsertOperation");
    }

    @Test
    public void testRemovedVariable() {
        String left = "class A { int x = 1; void foo() { } }";
        String right = "class A { void foo() { } }";
        
        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        assertFalse(diffs.isEmpty(), "Removing a field should produce AST operations");
        assertTrue(diffs.stream().anyMatch(op -> op.toString().contains("DeleteOperation")), "Should contain DeleteOperation");
    }

    @Test
    public void testModifiedMethodBody() {
        String left = "class A { void foo() { int x = 1; } }";
        String right = "class A { void foo() { int x = 2; } }";

        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        assertFalse(diffs.isEmpty(), "Modifying variable value should produce AST operations");
        assertTrue(diffs.stream().anyMatch(op -> op.toString().contains("UpdateOperation")), "Should contain UpdateOperation");
    }

    @Test
    public void testInvalidJavaCode() {
        String left = "class A { void foo() { int x = 1; } }";
        String right = "class A { void foo() { int x = 1; "; // Missing closing braces

        List<OperationData> diffs = JavaASTUtil.compareStrings("c1", "Test.java", left, right);
        // Depending on Spoon's strictness, it might return empty or throw exception which is caught
        // Just verify it doesn't crash the test runner
        assertNotNull(diffs);
    }
}
