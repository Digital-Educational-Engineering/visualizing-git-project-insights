package codeparser;

import codeparser.generators.*;
import org.eclipse.jgit.api.Git;
import org.eclipse.jgit.lib.Repository;
import org.eclipse.jgit.revwalk.RevCommit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.io.FileWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

public class MetricGeneratorsTest {

    @TempDir
    Path tempRepoDir;

    @TempDir
    Path tempOutputDir;

    @Test
    public void testAllGenerators() throws Exception {
        File repoDir = tempRepoDir.toFile();
        File outDir = tempOutputDir.toFile();

        try (Git git = Git.init().setDirectory(repoDir).call()) {
            // 1. Commit 1: Create initial Java and FXML files
            File javaFile = new File(repoDir, "Test.java");
            try (FileWriter writer = new FileWriter(javaFile)) {
                writer.write("public class Test {\n" +
                             "    public void hello() {\n" +
                             "        System.out.println(\"Hello\");\n" +
                             "    }\n" +
                             "}\n");
            }

            File fxmlFile = new File(repoDir, "layout.fxml");
            try (FileWriter writer = new FileWriter(fxmlFile)) {
                writer.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                             "<VBox prefHeight=\"200.0\" xmlns=\"http://javafx.com/javafx/16\">\n" +
                             "    <Label text=\"Welcome\"/>\n" +
                             "</VBox>\n");
            }

            git.add().addFilepattern("Test.java").addFilepattern("layout.fxml").call();
            git.commit()
                    .setMessage("Initial commit")
                    .setAuthor("Alice", "alice@test.com")
                    .setCommitter("Alice", "alice@test.com")
                    .call();

            // 2. Commit 2: Modify both Java and FXML files
            try (FileWriter writer = new FileWriter(javaFile)) {
                writer.write("public class Test {\n" +
                             "    public void hello() {\n" +
                             "        System.out.println(\"Hello, World!\");\n" +
                             "    }\n" +
                             "    public void extra() {}\n" +
                             "}\n");
            }

            try (FileWriter writer = new FileWriter(fxmlFile)) {
                writer.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" +
                             "<VBox prefHeight=\"300.0\" xmlns=\"http://javafx.com/javafx/16\">\n" +
                             "    <Label text=\"Welcome\"/>\n" +
                             "    <Button text=\"Click Me\"/>\n" +
                             "</VBox>\n");
            }

            git.add().addFilepattern("Test.java").addFilepattern("layout.fxml").call();
            git.commit()
                    .setMessage("Updated logic and view")
                    .setAuthor("Bob", "bob@test.com")
                    .setCommitter("Bob", "bob@test.com")
                    .call();

            // Load repository using JGitUtil
            JGitUtil jGitUtil = JGitUtil.createNewInstance();
            jGitUtil.setRepository(repoDir.getAbsolutePath());
            Repository repository = jGitUtil.getRepository();
            List<RevCommit> commits = jGitUtil.getCommits();

            assertEquals(2, commits.size());

            // Instantiate and run generators
            List<MetricGenerator> generators = Arrays.<MetricGenerator>asList(
                    new CommitInfoGenerator(),
                    new AstDiffGenerator(),
                    new FxmlDiffGenerator(),
                    new LineDiffGenerator()
            );

            String repoName = "test-repo";
            for (MetricGenerator generator : generators) {
                generator.generate(outDir.getAbsolutePath(), repoName, repository, commits);
            }

            // Verify outputs
            File commitsCsv = new File(outDir, repoName + "-commits.csv");
            File locCsv = new File(outDir, repoName + "-loc.csv");
            File astCsv = new File(outDir, repoName + "-ast.csv");
            File fxmlCsv = new File(outDir, repoName + "-fxml.csv");

            assertTrue(commitsCsv.exists(), "Commits CSV should be generated");
            assertTrue(locCsv.exists(), "LOC CSV should be generated");
            assertTrue(astCsv.exists(), "AST CSV should be generated");
            assertTrue(fxmlCsv.exists(), "FXML CSV should be generated");

            // Read lines to verify they are non-empty and contain data
            List<String> commitLines = Files.readAllLines(commitsCsv.toPath());
            assertTrue(commitLines.size() > 1, "Commits CSV should contain header and rows");

            List<String> locLines = Files.readAllLines(locCsv.toPath());
            assertTrue(locLines.size() > 1, "LOC CSV should contain header and rows");

            List<String> astLines = Files.readAllLines(astCsv.toPath());
            assertTrue(astLines.size() > 1, "AST CSV should contain header and rows");

            List<String> fxmlLines = Files.readAllLines(fxmlCsv.toPath());
            assertTrue(fxmlLines.size() > 1, "FXML CSV should contain header and rows");
        }
    }
}
