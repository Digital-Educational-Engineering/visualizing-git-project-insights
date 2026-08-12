package codeparser;

import com.opencsv.bean.CsvBindByName;

/**
 * Data Transfer Object (DTO) representing detailed metadata for a Git commit.
 * CSV columns are mapped using OpenCSV package
 */
public class CommitData {

    /** The unique SHA-1 hash identifying the commit. */
    @CsvBindByName
    private String commitId;

    /** The name of the author who created the changes. */
    @CsvBindByName
    private String authorName;

    /** The email address of the author. */
    @CsvBindByName
    private String authorEmail;

    /**
     * The timestamp of when the commit was authored, formatted as an ISO-8601
     * string.
     */
    @CsvBindByName
    private String authorDate;

    /** The name of the committer who applied the commit. */
    @CsvBindByName
    private String committerName;

    /** The email address of the committer. */
    @CsvBindByName
    private String committerEmail;

    /**
     * The timestamp of when the commit was committed, formatted as an ISO-8601
     * string.
     */
    @CsvBindByName
    private String committerDate;

    /** The first line of the commit message. */
    @CsvBindByName
    private String shortMessage;

    /**
     * The full content of the commit message (with newlines and quotes sanitized).
     */
    @CsvBindByName
    private String fullMessage;

    /**
     * The number of parent commits (e.g., 0 for root, 1 for regular, 2+ for
     * merges).
     */
    @CsvBindByName
    private int parentCount;

    /** Semicolon-separated list of parent commit IDs. */
    @CsvBindByName
    private String parentCommitIds;

    /**
     * Constructs a new {@code CommitData} record containing metadata for a single
     * commit.
     *
     * @param commitId        the unique SHA-1 hash of the commit
     * @param authorName      the author's name
     * @param authorEmail     the author's email
     * @param authorDate      the author's date string
     * @param committerName   the committer's name
     * @param committerEmail  the committer's email
     * @param committerDate   the committer's date string
     * @param shortMessage    the short description of the commit
     * @param fullMessage     the complete commit message
     * @param parentCount     the number of parent commits
     * @param parentCommitIds the string listing parent commit IDs
     */
    public CommitData(String commitId, String authorName, String authorEmail, String authorDate,
            String committerName, String committerEmail, String committerDate,
            String shortMessage, String fullMessage, int parentCount, String parentCommitIds) {
        this.commitId = commitId;
        this.authorName = authorName;
        this.authorEmail = authorEmail;
        this.authorDate = authorDate;
        this.committerName = committerName;
        this.committerEmail = committerEmail;
        this.committerDate = committerDate;
        this.shortMessage = shortMessage;
        this.fullMessage = fullMessage;
        this.parentCount = parentCount;
        this.parentCommitIds = parentCommitIds;
    }

    public String getCommitId() {
        return commitId;
    }

    public void setCommitId(String commitId) {
        this.commitId = commitId;
    }

    public String getAuthorName() {
        return authorName;
    }

    public void setAuthorName(String authorName) {
        this.authorName = authorName;
    }

    public String getAuthorEmail() {
        return authorEmail;
    }

    public void setAuthorEmail(String authorEmail) {
        this.authorEmail = authorEmail;
    }

    public String getAuthorDate() {
        return authorDate;
    }

    public void setAuthorDate(String authorDate) {
        this.authorDate = authorDate;
    }

    public String getCommitterName() {
        return committerName;
    }

    public void setCommitterName(String committerName) {
        this.committerName = committerName;
    }

    public String getCommitterEmail() {
        return committerEmail;
    }

    public void setCommitterEmail(String committerEmail) {
        this.committerEmail = committerEmail;
    }

    public String getCommitterDate() {
        return committerDate;
    }

    public void setCommitterDate(String committerDate) {
        this.committerDate = committerDate;
    }

    public String getShortMessage() {
        return shortMessage;
    }

    public void setShortMessage(String shortMessage) {
        this.shortMessage = shortMessage;
    }

    public String getFullMessage() {
        return fullMessage;
    }

    public void setFullMessage(String fullMessage) {
        this.fullMessage = fullMessage;
    }

    public int getParentCount() {
        return parentCount;
    }

    public void setParentCount(int parentCount) {
        this.parentCount = parentCount;
    }

    public String getParentCommitIds() {
        return parentCommitIds;
    }

    public void setParentCommitIds(String parentCommitIds) {
        this.parentCommitIds = parentCommitIds;
    }
}
