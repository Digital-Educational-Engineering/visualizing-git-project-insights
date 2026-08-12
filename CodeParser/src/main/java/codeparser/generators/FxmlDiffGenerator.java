package codeparser.generators;

import codeparser.FXMLUtil;
import codeparser.OperationData;

import java.util.List;

/**
 * Concrete diff generator that parses and compares FXML layout XML files.
 * Saves XML structural differences to a CSV file with the {@code -fxml.csv} suffix.
 */
public class FxmlDiffGenerator extends AbstractFileDiffGenerator {

    @Override
    protected String getFileExtension() {
        return ".fxml";
    }

    @Override
    protected String getLogPrefix() {
        return "fxml";
    }

    @Override
    protected String getCsvFileNameSuffix() {
        return "-fxml.csv";
    }

    /**
     * Compares the left and right XML version of FXML files using {@link FXMLUtil}.
     */
    @Override
    protected List<OperationData> processDiff(String commitId, String path, String oldContent, String newContent) {
        return FXMLUtil.compareStrings(commitId, path, oldContent, newContent);
    }
}
