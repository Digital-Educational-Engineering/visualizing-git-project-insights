package codeparser.generators;

import codeparser.JavaASTUtil;
import codeparser.OperationData;

import java.util.List;

/**
 * Concrete diff generator that parses and compares Java source files using AST (Abstract Syntax Tree) comparison.
 * Saves detected fine-grained syntactical differences to a CSV file with the {@code -ast.csv} suffix.
 */
public class AstDiffGenerator extends AbstractFileDiffGenerator {

    @Override
    protected String getFileExtension() {
        return ".java";
    }

    @Override
    protected String getLogPrefix() {
        return "ast";
    }

    @Override
    protected String getCsvFileNameSuffix() {
        return "-ast.csv";
    }

    /**
     * Compares the left and right Java code version using {@link JavaASTUtil}.
     */
    @Override
    protected List<OperationData> processDiff(String commitId, String path, String oldContent, String newContent) {
        return JavaASTUtil.compareStrings(commitId, path, oldContent, newContent);
    }
}
