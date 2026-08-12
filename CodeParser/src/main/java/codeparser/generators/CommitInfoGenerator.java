package codeparser.generators;

import codeparser.CommitData;
import com.opencsv.bean.StatefulBeanToCsv;
import com.opencsv.bean.StatefulBeanToCsvBuilder;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;

import java.io.File;
import java.io.FileWriter;
import java.io.Writer;
import java.util.ArrayList;
import java.util.List;

/**
 * Metric generator that collects and processes JGit commit metadata (e.g. author, committer, dates, parent commits, messages)
 * and exports the results to a CSV file ending with {@code -commits.csv}.
 */
public class CommitInfoGenerator implements MetricGenerator {

    /**
     * Traverses the list of commits, builds {@link CommitData} instances, and writes them to a CSV file using OpenCSV.
     *
     * @param outputDir  the directory where the output CSV should be saved
     * @param repoName   the name of the repository being analyzed
     * @param repository the JGit Repository object
     * @param commits    the list of commits to analyze, ordered chronologically
     * @throws Exception if any IO error occurs
     */
    @Override
    public void generate(String outputDir, String repoName, Repository repository, List<RevCommit> commits) throws Exception {
        String csvFileName = outputDir + File.separator + repoName + "-commits.csv";
        try (Writer writer = new FileWriter(csvFileName)) {
            // Setup OpenCSV bean-to-csv writer
            StatefulBeanToCsv<CommitData> beanToCsv = new StatefulBeanToCsvBuilder<CommitData>(writer).build();

            List<CommitData> commitDataList = new ArrayList<>();

            for (int i = 0; i < commits.size(); i++) {
                RevCommit commit = commits.get(i);

                // Print periodic progress for repository commits analysis
                if (i % 50 == 0) {
                    System.out.println("  [commits] Processing commit " + (i + 1) + "/" + commits.size()
                            + ": " + commit.getId().getName());
                }

                String commitId = commit.getId().getName();
                String authorName = commit.getAuthorIdent().getName();
                String authorEmail = commit.getAuthorIdent().getEmailAddress();
                String authorDate = commit.getAuthorIdent().getWhenAsInstant().toString();
                String committerName = commit.getCommitterIdent().getName();
                String committerEmail = commit.getCommitterIdent().getEmailAddress();
                String committerDate = commit.getCommitterIdent().getWhenAsInstant().toString();
                
                // Sanitize messages to avoid double quotes issues in CSV format
                String shortMessage = commit.getShortMessage().replace("\"", "\"\"");
                String fullMessage = commit.getFullMessage().replace("\"", "\"\"").replace("\n", " ");
                int parentCount = commit.getParentCount();

                // Build a semi-colon separated string of parent commit hashes
                String parentCommitIds = "";
                if (parentCount > 0) {
                    for (int j = 0; j < parentCount; j++) {
                        if (j > 0) parentCommitIds += "; ";
                        parentCommitIds += commit.getParent(j).getId().getName();
                    }
                } else {
                    parentCommitIds = "None (root commit)";
                }

                commitDataList.add(new CommitData(
                        commitId, authorName, authorEmail, authorDate,
                        committerName, committerEmail, committerDate,
                        shortMessage, fullMessage, parentCount, parentCommitIds
                ));
            }

            // Write all gathered commit data elements to the CSV file
            beanToCsv.write(commitDataList);
            System.out.println("  CSV file generated: " + csvFileName + " (" + commitDataList.size() + " commits)");
        }
    }
}
