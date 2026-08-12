package codeparser;

import java.io.File;
import java.util.Arrays;
import java.util.List;

import codeparser.generators.*;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;

/**
 * Main entry point of the CodeParser application.
 * Orchestrates repository scanning across multiple grouped directories,
 * and executes different metric generators (Commit Info, AST Diff, FXML Diff,
 * LOC Diff)
 * for each repository.
 */
public class Main {

    /** The base directory path containing year-grouped folders of repositories. */
    private static final String REPOS_BASE_PATH = "data/repos";

    /**
     * Standard main method. Scans the base path for directories, loops over yearly
     * groups,
     * and triggers analysis for each repository nested within them.
     *
     * @param args command-line arguments (first argument can be a custom
     *             repositories base path)
     */
    public static void main(String[] args) {
        String reposBasePath = REPOS_BASE_PATH;
        if (args.length > 0 && args[0] != null && !args[0].trim().isEmpty()) {
            reposBasePath = args[0];
            System.out.println("Using custom repository base path: " + reposBasePath);
        } else {
            System.out.println("Using default repository base path: " + reposBasePath);
        }

        File baseDir = new File(reposBasePath);

        // Verify base directory exists
        if (!baseDir.exists() || !baseDir.isDirectory()) {
            System.err.println("Directory does not exist: " + reposBasePath);
            return;
        }

        // Retrieve and sort directories grouped by year (e.g. 2021_output, 2022_output,
        // ...)
        File[] yearDirs = baseDir.listFiles(f -> f != null && f.isDirectory());
        if (yearDirs == null || yearDirs.length == 0) {
            System.out.println("No year directories found in: " + REPOS_BASE_PATH);
            return;
        }
        Arrays.sort(yearDirs, (a, b) -> a.getName().compareTo(b.getName()));

        for (File yearDir : yearDirs) {
            String yearName = yearDir.getName();
            System.out.println("\n########## Processing year: " + yearName + " ##########");

            // Create output directory for this year's generated CSV files
            File outputDir = new File(yearName + "_csvs");
            if (!outputDir.exists()) {
                outputDir.mkdirs();
            }

            // Scan for repository directories inside the year directory
            File[] repoDirs = yearDir.listFiles(f -> f != null && f.isDirectory());
            if (repoDirs == null || repoDirs.length == 0) {
                System.out.println("No repositories found in: " + yearDir.getAbsolutePath());
                continue;
            }
            Arrays.sort(repoDirs, (a, b) -> a.getName().compareTo(b.getName()));

            System.out.println("Found " + repoDirs.length + " repositories to process");

            for (File repoDir : repoDirs) {
                String repoName = repoDir.getName();
                String repoPath = repoDir.getAbsolutePath();

                System.out.println("\n=== Processing repository: " + repoName + " ===");

                try {
                    // Process metrics collection for this repository
                    processRepository(repoPath, yearName, repoName, outputDir.getAbsolutePath());
                } catch (Exception e) {
                    System.err.println("Error processing repository " + repoName + ": " + e.getMessage());
                    e.printStackTrace();
                }
            }
        }

        System.out.println("\n=== All repositories processed ===");
    }

    /**
     * Initializes JGit utility for the target repository, gathers commits list, and
     * runs all metric generators (general commits info, AST diff, FXML diff, LOC
     * diff).
     *
     * @param repoPath  absolute path of the repository
     * @param yearName  name of the year/cohort directory
     * @param repoName  name of the repository
     * @param outputDir directory path where metric CSV files should be saved
     * @throws Exception if Git access or CSV generation fails
     */
    private static void processRepository(String repoPath, String yearName, String repoName, String outputDir) throws Exception {
        // Confirm it's a valid git repository containing a .git folder
        File gitDir = new File(repoPath, ".git");
        if (!gitDir.exists()) {
            System.out.println("Skipping " + repoName + " - not a git repository");
            return;
        }

        System.out.println("Setting up repository: " + repoPath);

        // Create a fresh JGitUtil instance to avoid caching conflicts
        JGitUtil jGitUtil = JGitUtil.createNewInstance();
        jGitUtil.setRepository(repoPath);
        List<RevCommit> commits = jGitUtil.getCommits();
        Repository repository = jGitUtil.getRepository();

        System.out.println("Repository: " + repository.getDirectory().getAbsolutePath());
        System.out.println("Total commits to analyze: " + commits.size());

        // Define the suite of metric generators to run against this repository
        List<MetricGenerator> generators = Arrays.<MetricGenerator>asList(
                new CommitInfoGenerator(),
                new AstDiffGenerator(),
                new FxmlDiffGenerator(),
                new LineDiffGenerator());

        // Run each generator
        for (MetricGenerator generator : generators) {
            generator.generate(outputDir, yearName + "-" + repoName, repository, commits);
        }

        // Close repository to release resources
        repository.close();
    }
}
