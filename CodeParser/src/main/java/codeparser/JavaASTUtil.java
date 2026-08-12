package codeparser;

import java.util.ArrayList;
import java.util.List;

import gumtree.spoon.AstComparator;
import gumtree.spoon.diff.Diff;
import gumtree.spoon.diff.operations.Operation;

/**
 * Utility class for parsing and comparing Java source code using Abstract
 * Syntax Trees (AST).
 * Employs {@code gumtree-spoon-ast-diff} to find fine-grained syntactical
 * differences between
 * two versions of a Java source code string.
 */
public class JavaASTUtil {

    /**
     * Compares the left (original) and right (modified) Java source strings using
     * AST comparison.
     * Maps syntax tree differences to a list of {@link OperationData} objects.
     *
     * @param commitId the hash of the commit under analysis
     * @param filePath the path of the Java file being compared
     * @param left     the original file content
     * @param right    the new file content
     * @return a list of AST difference operations; empty if no changes or
     *         comparison fails
     */
    public static List<OperationData> compareStrings(String commitId, String filePath, String left, String right) {
        List<OperationData> operationData = new ArrayList<>();
        AstComparator comparator = new AstComparator();
        Diff diff;
        try {
            // Compare left and right Java code using GumTree Spoon (creates two ASTs from
            // left and right and compares)
            diff = comparator.compare(left, right);
            if (diff != null) {
                // Loop through all fine-grained AST operations detected (e.g. inserts, deletes,
                // updates)
                for (Operation<?> op : diff.getAllOperations()) {
                    OperationData operationDTO = parseOperation(op, commitId, filePath);
                    operationData.add(operationDTO);
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
        }

        return operationData;
    }

    /**
     * Extracts structural metadata and line information from a Spoon AST operation
     * and compiles it into an {@link OperationData}.
     *
     * @param op       the GumTree Spoon AST operation
     * @param commitId the identifier of the commit
     * @param filePath the path to the Java file
     * @return a compiled {@code OperationData} containing detail-level metadata
     */
    private static OperationData parseOperation(Operation<?> op, String commitId, String filePath) {
        // e.g. "InsertOperation", "DeleteOperation", etc.
        String operationType = op.getClass().getSimpleName();

        // Extract element type (e.g. "CtMethodImpl", "CtBinaryOperatorImpl") from
        // string representation
        String elementType = op.toString().split(" ")[1];

        // Extract source node coordinates if present and valid
        String beforeLineStart = op.getSrcNode() != null && op.getSrcNode().getPosition().isValidPosition()
                ? String.valueOf(op.getSrcNode().getPosition().getLine())
                : null;
        String beforeLineEnd = op.getSrcNode() != null && op.getSrcNode().getPosition().isValidPosition()
                ? String.valueOf(op.getSrcNode().getPosition().getEndLine())
                : null;

        // Extract destination node coordinates if present and valid (e.g. for moves or
        // insertions)
        String afterLineStart = op.getDstNode() != null && op.getDstNode().getPosition().isValidPosition()
                ? String.valueOf(op.getDstNode().getPosition().getLine())
                : null;
        String afterLineEnd = op.getDstNode() != null && op.getDstNode().getPosition().isValidPosition()
                ? String.valueOf(op.getDstNode().getPosition().getEndLine())
                : null;

        // Retrieve the path of the element in the AST (provides hierarchical context)
        String elementBeforeLocation = op.getSrcNode() != null ? op.getSrcNode().getPath().toString() : null;
        String elementAfterLocation = op.getDstNode() != null ? op.getDstNode().getPath().toString() : null;

        return new OperationData(commitId, filePath, operationType, elementType,
                beforeLineStart, beforeLineEnd, afterLineStart, afterLineEnd,
                elementBeforeLocation, elementAfterLocation);
    }
}
