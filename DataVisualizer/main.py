"""
Main driver script for the DataVisualizer program.
Coordinates data ingestion of commit, AST, FXML, and lines of code (LOC) metrics,
performs cross-metric merges, calculates yearly/team metrics, and generates
visualizations (growth trends, cumulative contributions per student).
"""

from src.ingestor import DataIngestor
from src.processor import DataProcessor
from src.plotter import DataPlotter
import pandas as pd

def process_metric_df(metric_name, base_commits_df, ingestor):
    """
    Ingests raw data for a specific metric (ast, fxml, or loc) and merges it
    with basic commit metadata (author name, date, team grouping, unique IDs).

    Args:
        metric_name (str): Name of the metric to ingest (e.g., 'ast', 'fxml', 'loc').
        base_commits_df (pd.DataFrame): Preprocessed commits dataframe containing base metadata.
        ingestor (DataIngestor): DataIngestor instance for reading CSV files.

    Returns:
        pd.DataFrame: Merged dataframe containing detailed metric records decorated with
                      author and team identifiers. Returns empty DataFrame if no data found.
    """
    metric_df = ingestor.ingest_type(metric_name)
    if metric_df.empty:
        return pd.DataFrame()
        
    # Join with base_commits_df to get author, date, unique_id, etc.
    # We join on COMMITID, year, and team_name to be safe.
    # If COMMITID is not in base_commits_df (because it was filtered), it will be dropped in an inner join.
    merged_df = pd.merge(
        metric_df, 
        base_commits_df[["COMMITID", "year", "team_name", "AUTHORDATE", "unique_team_id", "unique_id"]], 
        on=["COMMITID", "year", "team_name"],
        how="inner"
    )
    
    if metric_name == "loc":
        # Calculate loc_changed: lines added + lines deleted
        if "LINESADDED" in merged_df.columns and "LINESDELETED" in merged_df.columns:
            merged_df["loc_changed"] = pd.to_numeric(merged_df["LINESADDED"], errors='coerce').fillna(0) + \
                                       pd.to_numeric(merged_df["LINESDELETED"], errors='coerce').fillna(0)
            
    return merged_df

def main():
    """
    Main orchestrator for data visualization pipeline:
    1. Ingests all commit logs and resolves dates/authors.
    2. Performs random shuffle to assign anonymous display team names (e.g., Team 1, Team 2) if anonymize is set.
    3. Merges commits, AST operations, FXML modifications, and LOC metrics.
    4. Computes daily/yearly growth statistics (median, mean, standard deviation).
    5. Generates cumulative charts for each team and metric up to project deadlines.
    """
    print("Starting data analysis...")
    
    # 1. Ingest
    import argparse
    import pathlib
    
    parser = argparse.ArgumentParser(description="DataVisualizer - Git Repos AST Visualizations")
    parser.add_argument("data_dir", nargs="?", default="data", help="Directory containing CSV metrics")
    parser.add_argument("--anonymize", "-a", action="store_true", help="Enable anonymization (shuffle teams, remove years, convert dates to days from first commit, output filenames with only team numbers)")
    args = parser.parse_args()
    
    data_dir = args.data_dir
    print(f"Using data directory: {data_dir}")
    if args.anonymize:
        print("Anonymization is ENABLED.")
    else:
        print("Anonymization is DISABLED.")
        
    ingestor = DataIngestor(data_dir)
    commits_df = ingestor.ingest_type("commits")
    
    if commits_df.empty:
        print(f"No commit data found. Please ensure CSV files are present in the directory: {data_dir}")
        return
        
    # 2. Process Commits
    processor = DataProcessor(commits_df)
    processed_commits_df = processor.process_commits()
    deadlines_file = pathlib.Path(data_dir) / "deadlines.csv"
    deadlines_df = ingestor.ingest_deadlines(str(deadlines_file))
    
    # Configure team names mapping
    unique_teams_global = list(processed_commits_df["unique_team_id"].unique())
    if args.anonymize:
        import random
        random.seed(42) # Use a fixed seed so the output is consistent across re-runs
        random.shuffle(unique_teams_global)
        team_mapping = {team: f"Team {i+1}" for i, team in enumerate(unique_teams_global)}
    else:
        # Keep original unique_team_id (which includes year and team name)
        team_mapping = {team: team for team in unique_teams_global}
    
    # 3. Process all metrics
    metrics = {
        "commits": {"df": processed_commits_df, "metric_col": None, "metric_name": "Commits"},
        "ast": {"df": process_metric_df("ast", processed_commits_df, ingestor), "metric_col": None, "metric_name": "AST Operations"},
        "fxml": {"df": process_metric_df("fxml", processed_commits_df, ingestor), "metric_col": None, "metric_name": "FXML Operations"},
        "loc": {"df": process_metric_df("loc", processed_commits_df, ingestor), "metric_col": "loc_changed", "metric_name": "LOC Changed"}
    }
    
    plotter = DataPlotter("plots")
    
    # Iterate and plot stats for each metric type
    for metric_key, config in metrics.items():
        metric_df = config["df"]
        metric_col = config["metric_col"]
        metric_name = config["metric_name"]
        
        if metric_df.empty:
            print(f"Skipping {metric_name} as no data was found.")
            continue
            
        print(f"\n--- Processing {metric_name} ---")
        
        # Get statistics for all authors in the current year
        yearly_stats = DataProcessor.get_yearly_daily_stats(metric_df, metric_col=metric_col)
        unique_teams = metric_df["unique_team_id"].unique()
        
        for team_id in unique_teams:
            print(f"Generating plots for team: {team_id} ({metric_name})")
            team_data = metric_df[metric_df["unique_team_id"] == team_id]
            year = team_data["year"].iloc[0] if not team_data.empty else None
            
            # Get deadlines for the current year
            team_deadlines = []
            final_deadline = None
            if year and not deadlines_df.empty:
                year_deadlines = deadlines_df[deadlines_df["Year"] == year]
                if not year_deadlines.empty:
                    deadline_cols = sorted([c for c in deadlines_df.columns if c.lower().startswith("deadline")])
                    raw_deadlines = [year_deadlines[col].iloc[0] for col in deadline_cols if col in year_deadlines.columns]
                    team_deadlines = [dl for dl in raw_deadlines if pd.notna(dl)]
                    if team_deadlines:
                        team_deadlines = sorted(team_deadlines)
                        final_deadline = team_deadlines[-1]
            
            stats = yearly_stats.get(year) if year else None
            median_series = stats["median"] if stats else None
            mean_series = stats["mean"] if stats else None
            std_series = stats["std"] if stats else None
            
            # Filter team data to exclude everything after the final deadline
            if final_deadline:
                team_data = DataProcessor.filter_by_deadline(team_data, final_deadline)
            
            # Full history plots
            suffix = f"_{metric_key}"
            team_display_name = team_mapping.get(team_id, team_id)
            
            # Set filename prefix (sanitize anonymized team name or use original unique_team_id)
            if args.anonymize:
                filename_prefix = team_display_name.replace(" ", "_")
            else:
                filename_prefix = team_id
            
            # Generate the charts
            plotter.plot_author_cumulative_commits(
                team_data, 
                team_id, 
                median_series=median_series, 
                mean_series=mean_series, 
                std_series=std_series, 
                suffix=suffix, 
                deadlines=team_deadlines, 
                right_limit=final_deadline, 
                metric_col=metric_col, 
                metric_name=metric_name, 
                team_display_name=team_display_name,
                filename_prefix=filename_prefix,
                anonymize_dates=args.anonymize
            )

if __name__ == "__main__":
    main()
