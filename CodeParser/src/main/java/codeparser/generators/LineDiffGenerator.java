package codeparser.generators;

import codeparser.LineDiffData;
import com.opencsv.bean.StatefulBeanToCsv;
import com.opencsv.bean.StatefulBeanToCsvBuilder;
import org.eclipse.jgit.diff.DiffEntry;
import org.eclipse.jgit.diff.DiffFormatter;
import org.eclipse.jgit.diff.Edit;
import org.eclipse.jgit.diff.EditList;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.patch.FileHeader;
import org.eclipse.jgit.patch.HunkHeader;
import org.eclipse.jgit.revwalk.RevCommit;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileWriter;
import java.io.Writer;
import java.util.List;

/**
 * Metric generator that calculates the traditional lines of code (LOC) changes
 * (lines added and lines deleted) per file across all commits in a repository,
 * exporting the metrics to a CSV file ending with {@code -loc.csv}.
 */
public class LineDiffGenerator implements MetricGenerator {

    /**
     * Scans through all repository commits, uses JGit {@link DiffFormatter} to extract
     * line-level differences for modified files, and writes LOC statistics to CSV.
     *
     * @param outputDir  the directory where the output CSV should be saved
     * @param repoName   the name of the repository being analyzed
     * @param repository the JGit Repository object
     * @param commits    the list of commits to analyze, ordered chronologically
     * @throws Exception if any IO error or git traversal error occurs
     */
    @Override
    public void generate(String outputDir, String repoName, Repository repository, List<RevCommit> commits) throws Exception {
        String csvFileName = outputDir + File.separator + repoName + "-loc.csv";
        try (Writer writer = new FileWriter(csvFileName)) {
            // Setup OpenCSV bean-to-csv writer
            StatefulBeanToCsv<LineDiffData> beanToCsv = new StatefulBeanToCsvBuilder<LineDiffData>(writer).build();

            int processedCommits = 0;
            int totalFiles = 0;

            for (int i = 0; i < commits.size(); i++) {
                RevCommit commit = commits.get(i);

                // Print periodic progress for LOC analysis
                if (i % 50 == 0) {
                    System.out.println("  [loc] Processing commit " + (i + 1) + "/" + commits.size()
                            + ": " + commit.getId().getName());
                }

                // Skip merge commits (focusing strictly on single parent commits)
                if (commit.getParentCount() != 1) {
                    continue;
                }

                RevCommit parentCommit = commit.getParent(0);

                // Setup JGit DiffFormatter to compare trees
                try (ByteArrayOutputStream out = new ByteArrayOutputStream();
                     DiffFormatter diffFormatter = new DiffFormatter(out)) {

                    diffFormatter.setRepository(repository);
                    diffFormatter.setDetectRenames(true); // Track renamed files

                    List<DiffEntry> diffs = diffFormatter.scan(parentCommit.getTree(), commit.getTree());

                    for (DiffEntry diff : diffs) {
                        String filePath = diff.getNewPath();
                        // Handle deleted files where the new path points to /dev/null
                        if (filePath.equals("/dev/null")) {
                            filePath = diff.getOldPath();
                        }

                        int linesAdded = 0;
                        int linesDeleted = 0;

                        // Parse Hunks of file modifications to determine lines added/deleted
                        FileHeader fileHeader = diffFormatter.toFileHeader(diff);
                        if (fileHeader != null && fileHeader.getHunks() != null) {
                            for (HunkHeader hunk : fileHeader.getHunks()) {
                                if (hunk != null) {
                                    EditList editList = hunk.toEditList();
                                    if (editList != null) {
                                        for (Edit edit : editList) {
                                            if (edit != null) {
                                                linesDeleted += edit.getEndA() - edit.getBeginA();
                                                linesAdded += edit.getEndB() - edit.getBeginB();
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        // Write calculated DTO to CSV
                        beanToCsv.write(new LineDiffData(commit.getName(), filePath, linesAdded, linesDeleted));
                        totalFiles++;
                    }

                    processedCommits++;
                }
            }
            System.out.println("  CSV file generated: " + csvFileName + " (" + processedCommits + " commits, " + totalFiles + " file diffs)");
        }
    }
}
