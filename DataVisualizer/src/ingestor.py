"""
Data Ingestion Utility for DataVisualizer.
Loads and compiles raw CSV code metric logs exported by CodeParser,
and parses group project deadlines.
"""

import pandas as pd
import pathlib
import re

class DataIngestor:
    """
    Handles file-system searches and reads CSV metric reports.
    Injects team identifier metadata extracted from filenames during ingestion.
    """
    
    def __init__(self, root_dir: str):
        """
        Initializes the DataIngestor with a root data folder.

        Args:
            root_dir (str): Relative or absolute path to the data folder.
        """
        self.root_path = pathlib.Path(root_dir)
        # Regex to match files like: 2021-team-01-ast.csv or test_ast.csv
        # Pattern 1: (year)-(team_name)-(data_type).csv
        # Pattern 2: test_(data_type).csv
        self.filename_pattern = re.compile(r"([^\-]+)-(.+)-(.+)\.csv")
        self.test_pattern = re.compile(r"test_(.+)\.csv")

    def _extract_metadata(self, filename: str):
        """
        Parses a filename using patterns to extract year, team name, and data type details.

        Args:
            filename (str): Base name of the file.

        Returns:
            dict: Directory of metadata containing 'year', 'team_name', and 'data_type' if match is successful;
                  None otherwise.
        """
        match = self.filename_pattern.match(filename)
        if match:
            return {
                "year": match.group(1),
                "team_name": match.group(2),
                "data_type": match.group(3)
            }
        
        test_match = self.test_pattern.match(filename)
        if test_match:
            return {
                "year": "2021",  # Default for tests
                "team_name": "test-team",
                "data_type": test_match.group(1)
            }
        return None

    def ingest_type(self, data_type: str) -> pd.DataFrame:
        """
        Recursively scans the root directory for CSV files of a specific metric type,
        reads them, and concatenates them into a single Pandas DataFrame.

        Args:
            data_type (str): The metric name suffix to look for (e.g. 'commits', 'ast', 'fxml', 'loc').

        Returns:
            pd.DataFrame: A unified DataFrame containing all loaded records with 'year' and
                          'team_name' columns appended. Returns empty DataFrame if none found.
        """
        all_dfs = []
        # Search recursively in the root directory for all CSVs
        for file_path in self.root_path.rglob("*.csv"):
            metadata = self._extract_metadata(file_path.name)
            if metadata and metadata["data_type"] == data_type:
                try:
                    # Skip empty files
                    if file_path.stat().st_size == 0:
                        continue
                    
                    df = pd.read_csv(file_path)
                    df["year"] = metadata["year"]
                    df["team_name"] = metadata["team_name"]
                    all_dfs.append(df)
                except Exception as e:
                    print(f"Error loading {file_path}: {e}")
        
        if not all_dfs:
            return pd.DataFrame()
            
        return pd.concat(all_dfs, ignore_index=True)

    def ingest_deadlines(self, file_path: str = "data/deadlines.csv"):
        """
        Loads the milestones/deadlines calendar from a CSV file.

        Args:
            file_path (str): Path to the deadlines configuration CSV. Defaults to 'data/deadlines.csv'.

        Returns:
            pd.DataFrame: Dataframe containing dates parsed into datetime objects for each academic year.
        """
        p = pathlib.Path(file_path)
        if not p.exists():
            print(f"Deadlines file not found: {file_path}")
            return pd.DataFrame()
            
        df = pd.read_csv(p)
        # Parse dates in DD/MM/YYYY format with UTC timezone for all columns starting with 'deadline'
        for col in df.columns:
            if col.lower().startswith("deadline"):
                df[col] = pd.to_datetime(df[col], format="%d/%m/%Y", utc=True)
            
        # Convert year to string for consistency
        df["Year"] = df["Year"].astype(str)
        return df

if __name__ == "__main__":
    # Quick sanity check
    ingestor = DataIngestor("data")
    commits_df = ingestor.ingest_type("commits")
    print(f"Loaded {len(commits_df)} commits.")
    if not commits_df.empty:
        print(commits_df.head())
