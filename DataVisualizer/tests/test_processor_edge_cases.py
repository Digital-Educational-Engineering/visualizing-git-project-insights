"""
Robustness and edge case unit tests for DataProcessor.
Checks empty dataframes, missing columns, and null deadlines.
"""

import pandas as pd
from src.processor import DataProcessor

def test_empty_dataframe_processing():
    # Calling process_commits on empty dataframe returns empty dataframe
    df = pd.DataFrame()
    processor = DataProcessor(df)
    processed = processor.process_commits()
    assert processed.empty

def test_missing_columns_handling():
    # DataFrame with missing required columns shouldn't crash
    df = pd.DataFrame({"some_other_col": [1, 2, 3]})
    processor = DataProcessor(df)
    processed = processor.process_commits()
    assert "unique_id" not in processed.columns
    assert "unique_team_id" not in processed.columns

def test_partial_columns_for_id_generation():
    # Only team_name and AUTHOREMAIL (no year)
    df = pd.DataFrame({
        "team_name": ["T1"],
        "AUTHOREMAIL": ["a@ex.com"]
    })
    processor = DataProcessor(df)
    processed = processor.process_commits()
    assert "unique_id" in processed.columns
    assert processed.iloc[0]["unique_id"] == "T1_a@ex.com"

def test_get_commit_counts_edge_cases():
    # Empty df
    assert DataProcessor.get_commit_counts(pd.DataFrame()).empty
    # Missing group_by column
    df = pd.DataFrame({"col1": [1, 2]})
    assert DataProcessor.get_commit_counts(df, group_by="non_existent").empty

def test_get_daily_commits_edge_cases():
    # Empty df
    assert DataProcessor.get_daily_commits(pd.DataFrame()).empty
    # Missing AUTHORDATE
    df = pd.DataFrame({"col1": [1, 2]})
    assert DataProcessor.get_daily_commits(df).empty

def test_get_yearly_daily_stats_edge_cases():
    # Empty df
    assert DataProcessor.get_yearly_daily_stats(pd.DataFrame()) == {}
    # Missing columns
    df = pd.DataFrame({"year": ["2021"]})
    assert DataProcessor.get_yearly_daily_stats(df) == {}

def test_filter_by_time_window_edge_cases():
    # Empty df
    assert DataProcessor.filter_by_time_window(pd.DataFrame(), 2).empty
    # Missing AUTHORDATE
    df = pd.DataFrame({"col1": [1, 2]})
    assert len(DataProcessor.filter_by_time_window(df, 2)) == 2

def test_filter_by_deadline_edge_cases():
    # Empty df
    assert DataProcessor.filter_by_deadline(pd.DataFrame(), pd.Timestamp("2021-10-22")).empty
    # None deadline
    df = pd.DataFrame({"AUTHORDATE": [pd.Timestamp("2021-10-22")]})
    assert len(DataProcessor.filter_by_deadline(df, None)) == 1
