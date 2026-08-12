package codeparser;
 
import com.opencsv.bean.CsvBindByName;
 
/**
 * Data Transfer Object (DTO) representing an AST or XML element edit operation.
 * Used to store detail-level AST modifications (e.g., insertions, updates, deletions)
 * for Java classes or FXML XML nodes, mapped directly to CSV.
 */
public class OperationData {
     
    /** The commit hash in which this operation took place. */
    @CsvBindByName
    private String commitId;
 
    /** The path of the file that was modified. */
    @CsvBindByName
    private String filePath;
 
    /** The type of edit operation (e.g., Insert, Delete, Update, Move). */
    @CsvBindByName
    private String operationType;
 
    /** The type of code or XML element modified (e.g., Method, BinaryOperator, Button). */
    @CsvBindByName
    private String elementType;
 
    /** The starting line number in the original file (null if added). */
    @CsvBindByName
    private String beforeLineStart;
 
    /** The ending line number in the original file (null if added). */
    @CsvBindByName
    private String beforeLineEnd;
 
    /** The starting line number in the modified file (null if deleted). */
    @CsvBindByName
    private String afterLineStart;
 
    /** The ending line number in the modified file (null if deleted). */
    @CsvBindByName
    private String afterLineEnd;
 
    /** Structural representation or XPath of the element in the original file. */
    @CsvBindByName
    private String elementBeforeLocation;
 
    /** Structural representation or XPath of the element in the modified file. */
    @CsvBindByName
    private String elementAfterLocation;
 
    /**
     * Constructs a new {@code OperationData} describing a specific syntax change.
     *
     * @param commitId              the commit hash
     * @param filePath              the file path
     * @param operationType         the operation action (e.g., Insert/Delete/Update)
     * @param elementType           the language/structural construct affected
     * @param beforeLineStart       original start line
     * @param beforeLineEnd         original end line
     * @param afterLineStart        modified start line
     * @param afterLineEnd          modified end line
     * @param elementBeforeLocation original structural path/XPath
     * @param elementAfterLocation  modified structural path/XPath
     */
    public OperationData(String commitId, String filePath, String operationType, String elementType,
            String beforeLineStart, String beforeLineEnd,
            String afterLineStart, String afterLineEnd, String elementBeforeLocation, String elementAfterLocation) {
        this.commitId = commitId;
        this.filePath = filePath;
        this.operationType = operationType;
        this.elementType = elementType;
        this.beforeLineStart = beforeLineStart;
        this.beforeLineEnd = beforeLineEnd;
        this.afterLineStart = afterLineStart;
        this.afterLineEnd = afterLineEnd;
        this.elementBeforeLocation = elementBeforeLocation;
        this.elementAfterLocation = elementAfterLocation;
    }
 
    /**
     * Returns a string representation of the operation data, exposing all its attributes.
     *
     * @return string representation of this data object
     */
    @Override
    public String toString() {
        return "OperationData{" +
                "commitId='" + commitId + '\'' +
                ", filePath='" + filePath + '\'' +
                ", operationType='" + operationType + '\'' +
                ", elementType='" + elementType + '\'' +
                ", beforeLineStart='" + beforeLineStart + '\'' +
                ", beforeLineEnd='" + beforeLineEnd + '\'' +
                ", afterLineStart='" + afterLineStart + '\'' +
                ", afterLineEnd='" + afterLineEnd + '\'' +
                ", elementBeforeLocation='" + elementBeforeLocation + '\'' +
                ", elementAfterLocation='" + elementAfterLocation + '\'' +
                '}';
    }
}
