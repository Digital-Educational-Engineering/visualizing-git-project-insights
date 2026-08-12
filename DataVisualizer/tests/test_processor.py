"""
Unit tests for data preprocessing under DataProcessor.
Checks date parsing, GitHub Classroom bot filtering, team ID indexing,
and cumulative metrics aggregation pivot.
"""

import pandas as pd
from src.processor import DataProcessor

def test_unique_id_generation_with_year():
    """
    Ensures that a combination of year, team, and email generates
    unique IDs to isolate team cohorts across academic years.
    """
    data = {
        "year": ["2021", "2021", "2022"],
        "team_name": ["team-01", "team-01", "team-01"],
        "AUTHOREMAIL": ["a@ex.com", "b@ex.com", "a@ex.com"],
        "AUTHORDATE": ["2021-01-01", "2021-01-02", "2022-01-01"]
    }
    df = pd.DataFrame(data)
    processor = DataProcessor(df)
    processed_df = processor.process_commits()
    
    assert "unique_team_id" in processed_df.columns
    assert "unique_id" in processed_df.columns
    
    # Team in 2021 should be distinct from team in 2022
    assert processed_df.iloc[0]["unique_team_id"] == "2021_team-01"
    assert processed_df.iloc[2]["unique_team_id"] == "2022_team-01"
    
    # Authors should be unique across years even with same email
    assert processed_df.iloc[0]["unique_id"] == "2021_team-01_a@ex.com"
    assert processed_df.iloc[2]["unique_id"] == "2022_team-01_a@ex.com"
    assert processed_df.iloc[0]["unique_id"] != processed_df.iloc[2]["unique_id"]

def test_unique_id_fallback_no_year():
    """
    Ensures logic still works if year is missing (uses team_name).
    """
    data = {
        "team_name": ["team-01", "team-01", "team-02"],
        "AUTHOREMAIL": ["a@ex.com", "b@ex.com", "a@ex.com"],
        "AUTHORDATE": ["2021-01-01", "2021-01-02", "2021-01-01"]
    }
    df = pd.DataFrame(data)
    processor = DataProcessor(df)
    processed_df = processor.process_commits()
    
    # If year is missing, unique_id should still be generated using team_name
    assert "unique_id" in processed_df.columns
    assert processed_df.iloc[0]["unique_id"] == "team-01_a@ex.com"
    assert processed_df.iloc[2]["unique_id"] == "team-02_a@ex.com"

def test_date_parsing():
    """
    Verifies that date strings are successfully converted to timezone-aware datetime objects.
    """
    data = {
        "team_name": ["team-01"],
        "AUTHOREMAIL": ["a@ex.com"],
        "AUTHORDATE": ["2021-03-01 10:00:00"]
    }
    df = pd.DataFrame(data)
    processor = DataProcessor(df)
    processed_df = processor.process_commits()
    
    assert pd.api.types.is_datetime64_any_dtype(processed_df["AUTHORDATE"])
    assert processed_df.iloc[0]["AUTHORDATE"].year == 2021

def test_github_classroom_filtering():
    """
    Ensures bot commits are filtered out at the dataframe level.
    """
    data = {
        "team_name": ["team-01", "team-01", "team-01"],
        "AUTHORNAME": ["GitHub Classroom", "Real Author", "Another User"],
        "AUTHOREMAIL": ["github-classroom@example.com", "real@example.com", "bot@github-classroom.com"],
        "AUTHORDATE": ["2021-01-01", "2021-01-01", "2021-01-01"]
    }
    df = pd.DataFrame(data)
    processor = DataProcessor(df)
    processed_df = processor.process_commits()
    
    assert len(processed_df) == 1
    assert processed_df.iloc[0]["AUTHORNAME"] == "Real Author"
    # Should filter by name and email
    assert "GitHub Classroom" not in processed_df["AUTHORNAME"].values
    assert not processed_df["AUTHOREMAIL"].str.contains("github-classroom").any()

def test_team_uniqueness_across_years():
    """
    Ensures that the same team name in different years produces distinct unique_team_id entries.
    """
    data = {
        "year": ["2021", "2022"],
        "team_name": ["team-01", "team-01"],
        "AUTHORDATE": ["2021-01-01", "2022-01-01"],
        "AUTHOREMAIL": ["a@ex.com", "a@ex.com"]
    }
    df = pd.DataFrame(data)
    processor = DataProcessor(df)
    processed_df = processor.process_commits()
    
    unique_teams = processed_df["unique_team_id"].unique()
    assert len(unique_teams) == 2
    assert "2021_team-01" in unique_teams
    assert "2022_team-01" in unique_teams

def test_filter_by_deadline():
    """
    Ensures commits on the deadline day are included, but those after are removed.
    """
    # Deadline is 2021-10-22 (default 00:00:00)
    deadline = pd.Timestamp("2021-10-22", tz="UTC")
    data = {
        "AUTHORDATE": [
            pd.Timestamp("2021-10-22 10:00:00", tz="UTC"), # Should be included now
            pd.Timestamp("2021-10-22 23:59:00", tz="UTC"), # Should be included now
            pd.Timestamp("2021-10-23 00:01:00", tz="UTC")  # Should be filtered
        ]
    }
    df = pd.DataFrame(data)
    filtered_df = DataProcessor.filter_by_deadline(df, deadline)
    
    assert len(filtered_df) == 2
    assert filtered_df["AUTHORDATE"].max().day == 22

def test_metric_col_support():
    """
    Validates daily sums and count grouping over numeric metric columns.
    """
    data = {
        "unique_id": ["A1", "A1", "A2"],
        "AUTHORDATE": ["2021-01-01", "2021-01-01", "2021-01-02"],
        "loc_changed": [10, 20, 5]
    }
    df = pd.DataFrame(data)
    df["AUTHORDATE"] = pd.to_datetime(df["AUTHORDATE"])
    
    # Test get_commit_counts
    counts = DataProcessor.get_commit_counts(df, metric_col="loc_changed")
    assert counts["A1"] == 30
    assert counts["A2"] == 5
    
    # Test get_daily_commits
    daily = DataProcessor.get_daily_commits(df, metric_col="loc_changed")
    assert daily.loc[pd.Timestamp("2021-01-01").date(), "A1"] == 30
    assert daily.loc[pd.Timestamp("2021-01-02").date(), "A2"] == 5
