package codeparser;

import com.opencsv.bean.CsvBindByName;

/**
 * Data Transfer Object (DTO) for tracking lines of code (LOC) changes.
 * CSV columns are mapped using OpenCSV package.
 */
public class LineDiffData {

    /** The commit hash where the line changes occurred. */
    @CsvBindByName
    private String commitId;

    /** The path of the modified file within the repository. */
    @CsvBindByName
    private String filePath;

    /** The number of lines added in this file during the commit. */
    @CsvBindByName
    private int linesAdded;

    /** The number of lines deleted in this file during the commit. */
    @CsvBindByName
    private int linesDeleted;

    /**
     * Constructs a new {@code LineDiffData} container.
     *
     * @param commitId     the identifier of the commit
     * @param filePath     the path to the file
     * @param linesAdded   the count of added lines
     * @param linesDeleted the count of deleted lines
     */
    public LineDiffData(String commitId, String filePath, int linesAdded, int linesDeleted) {
        this.commitId = commitId;
        this.filePath = filePath;
        this.linesAdded = linesAdded;
        this.linesDeleted = linesDeleted;
    }

    public String getCommitId() {
        return commitId;
    }

    public void setCommitId(String commitId) {
        this.commitId = commitId;
    }

    public String getFilePath() {
        return filePath;
    }

    public void setFilePath(String filePath) {
        this.filePath = filePath;
    }

    public int getLinesAdded() {
        return linesAdded;
    }

    public void setLinesAdded(int linesAdded) {
        this.linesAdded = linesAdded;
    }

    public int getLinesDeleted() {
        return linesDeleted;
    }

    public void setLinesDeleted(int linesDeleted) {
        this.linesDeleted = linesDeleted;
    }
}
