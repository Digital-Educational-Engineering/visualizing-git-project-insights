package codeparser.generators;

import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;

import java.util.List;

/**
 * Interface defining the contract for code metric generators.
 * Implementations process a list of repository commits and export metrics to CSV format.
 */
public interface MetricGenerator {
    
    /**
     * Generates a CSV file containing computed metrics for the given repository.
     *
     * @param outputDir  the directory where the output CSV should be saved
     * @param repoName   the name of the repository being analyzed
     * @param repository the JGit Repository object
     * @param commits    the list of commits to analyze, ordered chronologically
     * @throws Exception if an error occurs during file generation or JGit traversal
     */
    void generate(String outputDir, String repoName, Repository repository, List<RevCommit> commits) throws Exception;
}
