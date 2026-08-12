package codeparser;

import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;
import org.eclipse.jgit.revwalk.RevWalk;
import org.eclipse.jgit.storage.file.FileRepositoryBuilder;

/**
 * Singleton utility class for interacting with Git repositories, written with
 * the JGit library.
 * Used to retrieve and traverse commit history in order to create comparisions.
 */
public class JGitUtil {

    /** Singleton instance of JGitUtil. */
    private static JGitUtil instance;

    /** JGit builder utility to search and configure repository references. */
    private FileRepositoryBuilder builder;

    /** The active JGit Repository reference. */
    private Repository repository;

    /**
     * Initializes a new instance of JGitUtil and setups the FileRepositoryBuilder.
     */
    public JGitUtil() {
        this.builder = new FileRepositoryBuilder();
    }

    /**
     * Retrieves the singleton instance of {@code JGitUtil}.
     *
     * @return the singleton instance
     */
    public static JGitUtil getInstance() {
        if (instance == null) {
            instance = new JGitUtil();
        }
        return instance;
    }

    /**
     * Creates a new instance of {@code JGitUtil} for processing a repository.
     * Helpful to avoid caching issues when switching between different
     * repositories.
     *
     * @return a fresh JGitUtil instance
     */
    public static JGitUtil createNewInstance() {
        return new JGitUtil();
    }

    /**
     * Configures and loads the JGit Repository at the given filesystem path.
     * Closes the previous repository reference if it was open.
     *
     * @param filePath the absolute path of the repository root directory
     */
    public void setRepository(String filePath) {
        try {
            // Close previous repository reference if it exists to avoid resource leaks
            if (this.repository != null) {
                this.repository.close();
            }

            // Build the repository by locating the target .git directory
            this.repository = builder.setGitDir(new File(filePath + "/.git"))
                    .readEnvironment() // Load system git configs
                    .findGitDir() // Scan parent folders if necessary
                    .build();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    /**
     * Gets the currently loaded JGit {@link Repository} instance.
     *
     * @return the active Repository instance
     */
    public Repository getRepository() {
        return repository;
    }

    /**
     * Traverses the repository history starting from the HEAD commit, returning
     * all commits in chronological order (oldest to newest).
     *
     * @return a list of {@link RevCommit} objects
     */
    public List<RevCommit> getCommits() {
        List<RevCommit> commits = new ArrayList<>();
        try (RevWalk walk = new RevWalk(repository)) {
            // Start traversing from HEAD
            walk.markStart(walk.parseCommit(repository.resolve("HEAD")));
            for (RevCommit commit : walk) {
                commits.add(commit);
            }
            // Reverse the order of commits to get the oldest (root) first
            java.util.Collections.reverse(commits);

        } catch (Exception e) {
            e.printStackTrace();
        }
        return commits;
    }
}
