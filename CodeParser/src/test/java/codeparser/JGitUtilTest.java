package codeparser;

import org.eclipse.jgit.api.Git;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.io.FileWriter;
import java.nio.file.Path;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

public class JGitUtilTest {

    @TempDir
    Path tempDir;

    @Test
    public void testJGitUtilTraversal() throws Exception {
        // Initialize a new Git repository in the temporary directory
        File repoDir = tempDir.toFile();
        try (Git git = Git.init().setDirectory(repoDir).call()) {
            
            // Create a test file
            File testFile = new File(repoDir, "test.txt");
            try (FileWriter writer = new FileWriter(testFile)) {
                writer.write("Hello World");
            }
            
            // Add and commit
            git.add().addFilepattern("test.txt").call();
            RevCommit commit1 = git.commit()
                    .setMessage("First commit")
                    .setAuthor("Author Name", "author@email.com")
                    .setCommitter("Committer Name", "committer@email.com")
                    .call();
            
            // Update the file
            try (FileWriter writer = new FileWriter(testFile, true)) {
                writer.write("\nUpdated line");
            }
            
            // Add and commit again
            git.add().addFilepattern("test.txt").call();
            RevCommit commit2 = git.commit()
                    .setMessage("Second commit")
                    .setAuthor("Author Name", "author@email.com")
                    .setCommitter("Committer Name", "committer@email.com")
                    .call();

            // Set up JGitUtil
            JGitUtil jGitUtil = JGitUtil.createNewInstance();
            jGitUtil.setRepository(repoDir.getAbsolutePath());
            
            Repository repository = jGitUtil.getRepository();
            assertNotNull(repository);
            
            List<RevCommit> commits = jGitUtil.getCommits();
            
            // Should find exactly 2 commits
            assertEquals(2, commits.size());
            
            // Reordering: getCommits() is supposed to return oldest first
            assertEquals(commit1.getId().getName(), commits.get(0).getId().getName());
            assertEquals(commit2.getId().getName(), commits.get(1).getId().getName());
        }
    }
}
