package codeparser;

import java.io.StringReader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import javax.xml.parsers.DocumentBuilder;
import javax.xml.parsers.DocumentBuilderFactory;
import javax.xml.parsers.SAXParser;
import javax.xml.parsers.SAXParserFactory;

import org.w3c.dom.Document;
import org.w3c.dom.Node;
import org.xml.sax.Attributes;
import org.xml.sax.InputSource;
import org.xml.sax.Locator;
import org.xml.sax.helpers.DefaultHandler;
import org.xmlunit.builder.DiffBuilder;
import org.xmlunit.diff.Diff;
import org.xmlunit.diff.Difference;

/**
 * Utility class for parsing and comparing FXML (XML) layout files.
 * Uses XMLUnit to detect differences and a SAX parser to map XML nodes to their
 * line numbers.
 */
public class FXMLUtil {

    /**
     * Compares the left (original) and right (modified) FXML files.
     * Builds line maps for both documents and compares their DOM trees.
     *
     * @param commitId the hash of the commit
     * @param filePath the path to the FXML file
     * @param left     the original FXML string content
     * @param right    the modified FXML string content
     * @return a list of XML structural changes mapped to {@link OperationData} DTOs
     */
    public static List<OperationData> compareStrings(String commitId, String filePath, String left, String right) {
        List<OperationData> operationData = new ArrayList<>();

        try {
            // Build maps tracking the line numbers of XPath locations
            Map<String, Integer> leftLineMap = buildXPathLineMap(left);
            Map<String, Integer> rightLineMap = buildXPathLineMap(right);

            // Compare the XML structures using XMLUnit, ignoring whitespace differences
            Diff diff = DiffBuilder.compare(left)
                    .withTest(right)
                    .checkForSimilar()
                    .ignoreWhitespace()
                    .build();

            if (diff.hasDifferences()) {
                DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
                DocumentBuilder builder = factory.newDocumentBuilder();
                Document oldDoc = builder.parse(new InputSource(new StringReader(left)));
                Document newDoc = builder.parse(new InputSource(new StringReader(right)));

                // Process each difference found by XMLUnit
                for (Difference difference : diff.getDifferences()) {
                    OperationData op = parseDifference(difference, commitId, filePath,
                            oldDoc, newDoc, leftLineMap, rightLineMap);
                    if (op != null) {
                        operationData.add(op);
                    }
                }
            }

        } catch (Exception e) {
            System.err.println("Error parsing FXML files: " + e.getMessage());
            e.printStackTrace();
        }

        return operationData;
    }

    /**
     * Parses the FXML content using SAX and builds a map linking element XPaths to
     * their source line numbers.
     *
     * @param xmlContent the XML content to parse
     * @return a map of element path strings to line numbers
     */
    private static Map<String, Integer> buildXPathLineMap(String xmlContent) {
        Map<String, Integer> lineMap = new HashMap<>();
        try {
            SAXParserFactory factory = SAXParserFactory.newInstance();
            SAXParser saxParser = factory.newSAXParser();

            // Custom DefaultHandler to capture line coordinates using SAX Locator
            DefaultHandler handler = new DefaultHandler() {
                private Locator locator;
                private List<String> elementStack = new ArrayList<>();
                private Map<String, Integer> elementCountMap = new HashMap<>();

                @Override
                public void setDocumentLocator(Locator locator) {
                    this.locator = locator;
                }

                @Override
                public void startElement(String uri, String localName, String qName, Attributes attributes) {
                    if (locator != null) {
                        String elementPath = buildPath(qName);
                        elementStack.add(qName);
                        // Save the line number associated with this XPath
                        lineMap.put(elementPath, locator.getLineNumber());
                    }
                }

                @Override
                public void endElement(String uri, String localName, String qName) {
                    if (!elementStack.isEmpty()) {
                        elementStack.remove(elementStack.size() - 1);
                    }
                }

                /**
                 * Builds a pseudo-XPath string indicating the hierarchy of the current tag.
                 */
                private String buildPath(String element) {
                    StringBuilder path = new StringBuilder();
                    for (String e : elementStack) {
                        path.append("/").append(e);
                    }
                    path.append("/").append(element);

                    String pathStr = path.toString();
                    elementCountMap.put(pathStr, elementCountMap.getOrDefault(pathStr, 0) + 1);
                    // Add standard XPath 1-based indexing for sibling tags with the same name
                    if (elementCountMap.get(pathStr) > 1) {
                        pathStr += "[" + elementCountMap.get(pathStr) + "]";
                    }
                    return pathStr;
                }
            };

            saxParser.parse(new InputSource(new StringReader(xmlContent)), handler);
        } catch (Exception e) {
            System.err.println("Error building line map: " + e.getMessage());
        }
        return lineMap;
    }

    /**
     * Converts an XMLUnit {@link Difference} into an {@link OperationData} tracking
     * the change type and location.
     */
    private static OperationData parseDifference(Difference difference, String commitId, String filePath,
            Document oldDoc, Document newDoc,
            Map<String, Integer> leftLineMap,
            Map<String, Integer> rightLineMap) {
        String operationType = difference.getComparison().getType().toString();

        org.xmlunit.diff.Comparison comparison = difference.getComparison();
        org.xmlunit.diff.Comparison.Detail controlDetails = comparison.getControlDetails(); // node of original file
        org.xmlunit.diff.Comparison.Detail testDetails = comparison.getTestDetails(); // node of new File

        // Find modified XML element type
        String elementType = "XML_ELEMENT";
        if (controlDetails.getTarget() != null) {
            Node node = controlDetails.getTarget();
            elementType = node.getNodeName();
        } else if (testDetails.getTarget() != null) {
            Node node = testDetails.getTarget();
            elementType = node.getNodeName();
        }

        String beforeLineStart = null;
        String beforeLineEnd = null;
        String afterLineStart = null;
        String afterLineEnd = null;
        String elementBeforeLocation = null;
        String elementAfterLocation = null;

        // Map XPath position in control (original document) to line numbers
        if (controlDetails.getXPath() != null) {
            elementBeforeLocation = controlDetails.getXPath();
            Integer lineNum = findLineNumber(elementBeforeLocation, leftLineMap);
            if (lineNum != null) {
                beforeLineStart = String.valueOf(lineNum);
                beforeLineEnd = String.valueOf(lineNum);
            }
        }

        // Map XPath position in test (modified document) to line numbers
        if (testDetails.getXPath() != null) {
            elementAfterLocation = testDetails.getXPath();
            Integer lineNum = findLineNumber(elementAfterLocation, rightLineMap);
            if (lineNum != null) {
                afterLineStart = String.valueOf(lineNum);
                afterLineEnd = String.valueOf(lineNum);
            }
        }

        OperationData bean = new OperationData(commitId, filePath, operationType, elementType,
                beforeLineStart, beforeLineEnd, afterLineStart, afterLineEnd,
                elementBeforeLocation, elementAfterLocation);
        return bean;
    }

    /**
     * Resolves an XPath reference to its corresponding line number in the line map.
     * Attempts direct lookup, simplified lookup (removing indices), and partial
     * matching.
     *
     * @param xpath   the XPath to search
     * @param lineMap the line map built by SAX
     * @return the resolved line number, or null if not found
     */
    private static Integer findLineNumber(String xpath, Map<String, Integer> lineMap) {
        if (lineMap.containsKey(xpath)) {
            return lineMap.get(xpath);
        }

        // Remove index qualifiers like [1], [2] to attempt fallback matching
        String simplifiedPath = xpath.replaceAll("\\[\\d+\\]", "");
        if (lineMap.containsKey(simplifiedPath)) {
            return lineMap.get(simplifiedPath);
        }

        // Perform substring checks for partial paths
        for (Map.Entry<String, Integer> entry : lineMap.entrySet()) {
            if (entry.getKey().contains(simplifiedPath) || simplifiedPath.contains(entry.getKey())) {
                return entry.getValue();
            }
        }

        return null;
    }
}
