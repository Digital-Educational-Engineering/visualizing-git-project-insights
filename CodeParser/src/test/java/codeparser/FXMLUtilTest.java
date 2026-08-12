package codeparser;

import org.junit.jupiter.api.Test;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

public class FXMLUtilTest {

    @Test
    public void testEquivalentXML() {
        String xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox></VBox>";
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", xml, xml);
        assertTrue(diffs.isEmpty(), "Equivalent XML strings should have no diffs");
    }

    @Test
    public void testAttributeModification() {
        String left = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox prefHeight=\"200.0\"></VBox>";
        String right = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox prefHeight=\"300.0\"></VBox>";
        
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", left, right);
        assertFalse(diffs.isEmpty(), "Attribute modification should produce diffs");
        assertTrue(diffs.stream().anyMatch(op -> "VBox".equals(op.toString()) || op.toString().contains("VBox")), "Should detect VBox modification");
    }

    @Test
    public void testElementInsertion() {
        String left = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox></VBox>";
        String right = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox><Button text=\"Click\"/></VBox>";
        
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", left, right);
        assertFalse(diffs.isEmpty(), "Element insertion should produce diffs");
        assertTrue(diffs.stream().anyMatch(op -> op.toString().contains("Button") || op.toString().contains("XML_ELEMENT")), "Should detect Button insertion");
    }

    @Test
    public void testElementDeletion() {
        String left = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox><Button text=\"Click\"/></VBox>";
        String right = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox></VBox>";
        
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", left, right);
        assertFalse(diffs.isEmpty(), "Element deletion should produce diffs");
    }

    @Test
    public void testReordering() {
        String left = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox><Label/><Button/></VBox>";
        String right = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox><Button/><Label/></VBox>";
        
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", left, right);
        assertFalse(diffs.isEmpty(), "Reordering elements should produce diffs");
    }

    @Test
    public void testNamespaces() {
        String left = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox xmlns=\"http://javafx.com/javafx/16\" xmlns:fx=\"http://javafx.com/fxml/1\"></VBox>";
        String right = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><VBox xmlns=\"http://javafx.com/javafx/17\" xmlns:fx=\"http://javafx.com/fxml/1\"></VBox>";
        
        List<OperationData> diffs = FXMLUtil.compareStrings("c1", "test.fxml", left, right);
        assertFalse(diffs.isEmpty(), "Namespace attribute modifications should be detected");
    }
}
