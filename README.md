# Visualizing Git Project Insights

This repository accompanies our publication, **"Visualizing Insights in Group Project-Based Software Courses Through Git Data"**:

[https://doi.org/10.1145/3795867.3831037](https://doi.org/10.1145/3795867.3831037)

Contact and citation details are provided at the end of this README.

---

This repository contains two programs to process and visualize student group project Git Repositories for research on how to create better metrics and visualizations to help instructors gather insights on how students are operating within teams, through objective data. 

The student group repositories analyzed with this tool consisted of a Java project with a JavaFX front end. As such this repository consists of two programs, a program written in Java to produce code metrics using an abstract syntax trees (ASTs), and a program written in Python to visualize the metrics produced.

The first program (CodeParser) inside of this repository is a program that generates CSVs from Git Repositories, by producing ASTs with each commit in a given repository and recording the changes by comparing the before and after ASTs. ASTs enabled better filtering of noise (for example, whitespace and/or auto-formatting changes that may not represent significant work by students). Additionally, ASTs also provided more details regarding changes when compared to line of code (LOC) changes and commits by themselves, providing which classes/methods were being worked on by students and enabling further insights to be gained. The metrics were recorded in a CSV format by the program.

The second program (DataVisualizer) inside this repository is a program written in Python in order to visualize the CSVs produced from the CodeParser program. Python was used due to the abundance of data science packages available, making the creation of visualizations from the metrics produced a little bit simpler.

N.B. Since the projects from the available dataset, when researching how to use ASTs to produce better metrics, also had a JavaFX front-end component that could not be processed through ASTs, a similar approach using an XML package (XMLUnit) was used to create equivalent metrics. Since this is the case, raw numbers created from ASTs and FXML files should not be compared directly, but only used to gain a sense of work being done across the project by students.

## Plots Produced
The following plots are produced with a line for each author in the analyzed repository, with a median line, 2 dates selected as deadlines, and a standard deviation shading for 1 and 2 standard deviations away from the mean:
* **Cumulative Commits**
  ![Cumulative Commits](ExamplePlots/XXXX_team-99_author_cumulative_growth_commits.png)
* **Cumulative Lines of Code Added/Deleted (Combined)**
  ![Cumulative Lines of Code Added/Deleted](ExamplePlots/XXXX_team-99_author_cumulative_growth_loc.png)
* **Cumulative AST Operations**
  ![Cumulative AST Operations](ExamplePlots/XXXX_team-99_author_cumulative_growth_ast.png)
* **Cumulative FXML Operations (if repositories are JavaFX projects)**
  ![Cumulative FXML Operations](ExamplePlots/XXXX_team-99_author_cumulative_growth_fxml.png)

## Project Dependencies

### 1. CodeParser (Java)
The `CodeParser` is a Maven-managed Java project built with **Java 17**. Its dependencies (declared in `pom.xml`) include:
* **JGit** (`org.eclipse.jgit:org.eclipse.jgit:7.3.0.202506031305-r`): Used to access and walk through Git repositories for further processing.
* **GumTree Spoon AST Diff** (`fr.inria.gforge.spoon.labs:gumtree-spoon-ast-diff:1.117`): Used for AST comparison on Java source code.
* **XMLUnit Core** (`org.xmlunit:xmlunit-core:2.9.1`): Used to compare FXML files.
* **OpenCSV** (`com.opencsv:opencsv:5.12.0`): Used for mapping and writing code metrics to CSV outputs.
* **JUnit Jupiter API** (`org.junit.jupiter:junit-jupiter-api:5.10.2`): Testing library used for unit test validation (scoped for tests).

### 2. DataVisualizer (Python)
The `DataVisualizer` requires **Python 3.x** (and **pip** to install packages) and relies on standard data analysis and plotting packages listed in `requirements.txt`:
* **pandas**: Used for data management.
* **matplotlib**: Used for basic plotting.
* **seaborn**: Used for further styling of plots.
* **pytest**: Testing framework used for running the Python test suite.

## Default Directories & Directory Formats
By default, the program expects data to be in the following directories if not specified as arguments:

### CodeParser Default Input Path: 
Git repositories are expected to be found in `CodeParser/data/repos`. Inside this folder, it is also expected that the repositories are organized and named as follows:
```
CodeParser/data/repos/
├── year1/
│   ├── team-01/  (contains .git folder)
│   ├── team-02/  (contains .git folder)
│   └── ...
└── year2/
    ├── team-01/  (contains .git folder)
    └── ...
```
### CodeParser Default Output Path: 
CodeParser will create folders named `<year>_csvs` (e.g., `year1_csvs`) relative to the execution working directory.

### DataVisualizer Default Input Path:  

CSVs are expected to be placed in `DataVisualizer/data/` in order to produce plots. If the run.sh script is used, the CSVs produced by CodeParser will be automatically placed here.

The visualizer also adds deadlines to plots if they are available.

The `deadlines.csv` defines yearly project milestone dates using the following columns:
* **Year**: The cohort academic year matching the grouping of the repositories (e.g., `year1` or `year2` as the example in the CodeParser Default Input Path section).
* **First Deadline**: The first milestone date (`DD/MM/YYYY`).
* **Subsequent Deadlines**: If there is more than one deadline, they can be added in subsequent columns (`DD/MM/YYYY`).

The CSVs are expected to be organized and named as follows:
```
DataVisualizer/data/
├── year1_csvs/
│   ├── year1-team-01-commits.csv
│   ├── year1-team-01-ast.csv
│   ├── year1-team-01-fxml.csv
│   ├── year1-team-01-loc.csv
│   ├── year1-team-02-commits.csv
│   └── ...
├── year2_csvs/
│   ├── year2-team-01-commits.csv
│   └── ...
└── deadlines.csv  (contains project milestones/deadlines)
```


### DataVisualizer Default Output Path: 
Plots will be output to `DataVisualizer/plots/` (Will be created if missing).


## Processing Pipelines

The data generation and visualization follow a sequential, structured pipeline through the files in each project.

### 1. CodeParser Pipeline (Java)
```
[Main.java] 
   └── Calls [JGitUtil.java] (Extracts commit log & opens repository tree walks)
   └── Executes [generators/*] (Iterates over commits & compares versions)
          ├── [CommitInfoGenerator.java] ──> Saves base author/date metadata to CSV
          ├── [LineDiffGenerator.java] ───> Saves lines added/deleted to CSV
          ├── [AstDiffGenerator.java] ────> Compares Java files via [JavaASTUtil.java] (GumTree AST) ──> Saves detailed DTOs to CSV
          └── [FxmlDiffGenerator.java] ───> Compares FXML files via [FXMLUtil.java] (XMLUnit + SAX) ───> Saves detailed DTOs to CSV
```
- **Main orchestrator (`Main.java`)**: Configures source paths and loops over year directories to analyze repositories.
- **Repository Setup (`JGitUtil.java`)**: Connects to the repository and retrieves chronological commit histories.
- **Metric Collection (`generators/`)**: Extracted metrics are parsed into DTOs (`CommitData`, `LineDiffData`, `OperationData`) and serialized to CSV files via `OpenCSV`.

### 2. DataVisualizer Pipeline (Python)
```
[main.py] (Coordinates execution flow)
   └── [src/ingestor.py] (Scans target folders and recursively parses CSV metrics in order to handle folder structure)
   └── [src/processor.py] (Cleans classroom bots, groups unique IDs, and aggregates yearly stats)
   └── [src/plotter.py] (Renders seaborn charts against cohort median/S.D. margins)
```
- **Ingestion (`src/ingestor.py`)**: Locates metrics files, matching them by filename structure to determine cohort year, team name, and data type. It also parses project milestones from `deadlines.csv`.
- **Processing (`src/processor.py`)**: Discards automated bot logs, builds unique IDs for teams and students, resolves date sequences, and calculates daily cumulative metrics along with yearly averages (median, mean, standard deviation).
- **Plotting (`src/plotter.py`)**: Takes processed student metrics and cohort stats to build line charts of cumulative progress over time, shaded error regions representing standard deviations, and vertical deadline markers, exporting them to PNG files. If any changes are to be made to the plots produced, they probably need to be done in this file.


## Running the Entire Pipeline

You can build and run both programs together from the root workspace directory using the provided `run.sh` script.

This script executes the following stages sequentially:
1. **Compile & Execute CodeParser:** Compiles the Java source files and runs `CodeParser` to generate metric CSV reports (`*_csvs` directories).
2. **Transfer Data:** Copies all generated `*_csvs` folders into the Python visualizer's input folder (`DataVisualizer/data/`).
3. **Run DataVisualizer:** Installs Python library dependencies and triggers the visualizer pipeline to generate plots inside `DataVisualizer/plots/`.

### Execution Command:
```bash
# Run with default paths (disabled anonymization)
./run.sh

# Run with a custom repository base directory for CodeParser
./run.sh --repo-dir /path/to/repositories

# Run with anonymization enabled (shuffles teams, removes years, changes dates to days-from-first-commit, and uses generic filenames)
./run.sh --anonymize

# Run with both a custom repository base directory and anonymization enabled
./run.sh --repo-dir /path/to/repositories --anonymize
```

## Running the Programs Separately

If you prefer to run the components independently, you can use the corresponding shell scripts in the root directory.

### 1. Run CodeParser Separately
Compiles the Java project and executes the AST parser using the default repository folder:
```bash
# Run using the default path
./run_codeparser.sh

# Run using a custom repository base directory
./run_codeparser.sh --repo-dir /path/to/repositories
```

### 2. Run DataVisualizer Separately
Installs Python package dependencies using **pip** and triggers chart generation using the default data directory (`DataVisualizer/data`).
```bash
# Run using the default data directory (DataVisualizer/data)
./run_datavisualizer.sh

# Run using a custom data directory
./run_datavisualizer.sh --data-dir /path/to/custom/csv_metrics_dir

# Run using the default data directory with anonymization enabled
./run_datavisualizer.sh --anonymize

# Run using a custom data directory with anonymization enabled
./run_datavisualizer.sh --data-dir /path/to/custom/csv_metrics_dir --anonymize
```


## Running the Projects Directly (Without Shell Scripts)

If you are not in a Bash environment (e.g., Windows Command Prompt) or prefer to invoke the compilers/interpreters directly:

### 1. Execute CodeParser Directly
Navigate into the `CodeParser` directory and use Maven:
```bash
cd CodeParser

# Build and execute with default repository path:
mvn clean compile exec:java -Dexec.mainClass="codeparser.Main"

# Execute specifying a custom repository folder path:
mvn compile exec:java -Dexec.mainClass="codeparser.Main" -Dexec.args="/path/to/custom/repositories"
```

### 2. Execute DataVisualizer Directly
Navigate into the `DataVisualizer` directory, ensure requirements are satisfied, and execute the Python module:
```bash
cd DataVisualizer

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Run using the default data directory path:
python main.py

# Run with anonymization enabled:
python main.py --anonymize

# Run specifying a custom CSV metrics folder path:
python main.py /path/to/custom/csv_metrics_dir

# Run specifying a custom CSV metrics folder path with anonymization enabled:
python main.py /path/to/custom/csv_metrics_dir --anonymize
```

## Generative AI Disclosure
Github Copilot and Google Antigravity was used to aid in the development of the code in this repository.

---

## License

This project is licensed under the **Apache License 2.0**.

- You are free to use, modify, and redistribute the code under Apache-2.0 terms.
- Please retain license and notice text when redistributing.
- See the [LICENSE](LICENSE) file for full terms.

---

## Authors and Contact

**Authors**
- Aaron Song, University of Auckland
- Juho Leinonen, Aalto University
- Nasser Giacaman, University of Auckland

**Contact**
For any questions, please reach out to the authors:

- Aaron Song: ason720@aucklanduni.ac.nz
- Juho Leinonen: juho.2.leinonen@aalto.fi
- Nasser Giacaman: n.giacaman@auckland.ac.nz

---

## Citation

If you use this software in academic work, please cite the associated paper.

```bibtex
@inproceedings{visualizing_git_insights_2026,
   title   = {Visualizing Insights in Group Project-Based Software Courses Through Git Data},
   author  = {Aaron Song and Juho Leinonen and Nasser Giacaman},
   booktitle = {In Proceedings of the 2nd ACM Virtual Global Computing Education Conference},
   series = {SIGCSE Virtual 2026},
   location = {Virtual Event, USA},
   date    = {2026},
   doi     = {10.1145/3795867.3831037},
   url = {https://doi.org/10.1145/3795867.3831037},
   publisher = {Association for Computing Machinery},
   address = {New York, NY, USA}
}
```
