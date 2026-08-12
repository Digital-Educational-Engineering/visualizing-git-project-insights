package codeparser.generators;

import codeparser.OperationData;
import com.opencsv.bean.StatefulBeanToCsv;
import com.opencsv.bean.StatefulBeanToCsvBuilder;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;
import org.eclipse.jgit.treewalk.TreeWalk;

import java.io.File;
import java.io.FileWriter;
import java.io.Writer;
import java.util.List;

/**
 * Abstract class that implements MetricGenerator to provide template method for
 * traversing commits using JGitUtil singleton class.
 */
public abstract class AbstractFileDiffGenerator implements MetricGenerator {

    /**
     * Gets the file extension to process.
     *
     * @return the target file extension string
     */
    protected abstract String getFileExtension();

    /**
     * Gets the prefix utilized when printing logging statements to the console.
     *
     * @return the log prefix string
     */
    protected abstract String getLogPrefix();

    /**
     * Gets the suffix used to construct the output CSV filename.
     *
     * @return the CSV file name suffix
     */
    protected abstract String getCsvFileNameSuffix();

    /**
     * Finds the differences between the original and modified contents of a single
     * file.
     * Implemented by subclasses to perform AST or XML-level differential analysis.
     *
     * @param commitId   the identifier of the commit
     * @param path       the relative path of the file
     * @param oldContent the previous content of the file (before the commit)
     * @param newContent the new content of the file (after the commit)
     * @return a list of operation beans representing structural changes
     */
    protected abstract List<OperationData> processDiff(String commitId, String path, String oldContent,
            String newContent);

    /**
     * Iterates over all non-merge commits, walks their tree difference against
     * their parent,
     * extracts changes in files of the target extension, and writes the compared
     * operations to CSV.
     *
     * @param outputDir  the directory where the output CSV should be saved
     * @param repoName   the name of the repository being analyzed
     * @param repository the JGit Repository object
     * @param commits    the list of commits to analyze, ordered chronologically
     * @throws Exception if any IO or Git parsing error occurs
     */
    @Override
    public void generate(String outputDir, String repoName, Repository repository, List<RevCommit> commits)
            throws Exception {
        String csvFileName = outputDir + File.separator + repoName + getCsvFileNameSuffix();
        try (Writer writer = new FileWriter(csvFileName)) {
            // Build the OpenCSV bean mapping writer
            StatefulBeanToCsv<OperationData> beanToCsv = new StatefulBeanToCsvBuilder<OperationData>(writer).build();

            int processedCommits = 0;
            int operationsFound = 0;

            for (RevCommit commit : commits) {
                // Focus only on standard non-merge commits (exactly one parent)
                if (commit.getParentCount() == 1) {
                    RevCommit parentCommit = commit.getParent(0);
                    if (parentCommit != null) {
                        // Traverse the repository tree comparing the parent state vs the current commit
                        // state
                        try (TreeWalk treeWalk = new TreeWalk(repository)) {
                            treeWalk.setRecursive(true);
                            treeWalk.addTree(parentCommit.getTree());
                            treeWalk.addTree(commit.getTree());
                            while (treeWalk.next()) {
                                String path = treeWalk.getPathString();
                                // Filter by file extension
                                if (path == null || path.isEmpty() || !path.endsWith(getFileExtension())) {
                                    continue;
                                }
                                // Ensure we are dealing with files and not directories
                                if (treeWalk.getFileMode(0).equals(treeWalk.getFileMode(1))) {
                                    // Skip if file hash has not changed (no modifications)
                                    if (treeWalk.idEqual(0, 1)) {
                                        continue;
                                    }
                                    // Read the file contents before and after the commit
                                    String oldFileContent = new String(
                                            repository.open(treeWalk.getObjectId(0)).getBytes());
                                    String newFileContent = new String(
                                            repository.open(treeWalk.getObjectId(1)).getBytes());
                                    System.out.println("  [" + getLogPrefix() + "] " + commit.getName() + " " + path);

                                    // Process the differences using the subclass implementation
                                    List<OperationData> operationData = processDiff(commit.getName(), path,
                                            oldFileContent, newFileContent);
                                    for (OperationData operation : operationData) {
                                        beanToCsv.write(operation);
                                        operationsFound++;
                                    }
                                }
                            }
                        }
                    }
                    processedCommits++;
                }
            }
            System.out.println("  CSV file generated: " + csvFileName + " (" + processedCommits + " commits, "
                    + operationsFound + " operations)");
        }
    }
}
