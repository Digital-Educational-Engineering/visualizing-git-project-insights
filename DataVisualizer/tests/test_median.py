"""
Unit tests for checking statistical calculations (median, mean, std) over dates.
Verifies correct cumulative cohort aggregations under DataProcessor.
"""

import pandas as pd
from src.processor import DataProcessor

def test_yearly_daily_stats():
    """
    Validates calculations of yearly cohort statistics (median, mean, standard deviation)
    on a small daily commits dataset.
    """
    # Setup authors from different teams but same year
    data = {
        "year": ["2021"] * 6,
        "team_name": ["T1", "T1", "T2", "T2", "T3", "T3"],
        "unique_id": ["A1", "A1", "A2", "A2", "A3", "A3"],
        "AUTHORDATE": [
            "2021-01-01", "2021-01-02", # A1: 1, 2
            "2021-01-01", "2021-01-03", # A2: 1, 1, 2
            "2021-01-02", "2021-01-02"  # A3: 0, 2, 2
        ]
    }
    df = pd.DataFrame(data)
    df["AUTHORDATE"] = pd.to_datetime(df["AUTHORDATE"])
    
    stats = DataProcessor.get_yearly_daily_stats(df)
    
    assert "2021" in stats
    median_series = stats["2021"]["median"]
    mean_series = stats["2021"]["mean"]
    std_series = stats["2021"]["std"]
    
    # Expected Cumulative Matrix:
    # Date       | A1 | A2 | A3 | Median
    # 2021-01-01 | 1  | 1  | 0  | 1.0
    # 2021-01-02 | 2  | 1  | 2  | 2.0
    # 2021-01-03 | 2  | 2  | 2  | 2.0
    
    assert median_series.iloc[0] == 1.0 # 2021-01-01
    assert median_series.iloc[1] == 2.0 # 2021-01-02
    assert median_series.iloc[2] == 2.0 # 2021-01-03
    
    # Check mean values
    # Date       | A1 | A2 | A3 | Mean
    # 2021-01-01 | 1  | 1  | 0  | 2/3 = 0.666...
    # 2021-01-02 | 2  | 1  | 2  | 5/3 = 1.666...
    # 2021-01-03 | 2  | 2  | 2  | 6/3 = 2.0
    assert abs(mean_series.iloc[0] - 0.6666) < 0.001
    assert abs(mean_series.iloc[1] - 1.6666) < 0.001
    assert mean_series.iloc[2] == 2.0
    
    # std should be populated
    assert not std_series.isna().any()

def test_stats_empty_df():
    """
    Verifies that calling statistics calculator on empty dataframe
    returns an empty result dictionary.
    """
    stats = DataProcessor.get_yearly_daily_stats(pd.DataFrame())
    assert stats == {}

def test_yearly_daily_stats_with_metric_col():
    """
    Ensures calculations behave properly when an explicit metric value column
    is passed to the statistics aggregator.
    """
    data = {
        "year": ["2021"] * 4,
        "team_name": ["T1", "T1", "T2", "T2"],
        "unique_id": ["A1", "A1", "A2", "A2"],
        "AUTHORDATE": ["2021-01-01", "2021-01-02", "2021-01-01", "2021-01-03"],
        "metric_val": [10, 5, 20, 5]
    }
    df = pd.DataFrame(data)
    df["AUTHORDATE"] = pd.to_datetime(df["AUTHORDATE"])
    
    stats = DataProcessor.get_yearly_daily_stats(df, metric_col="metric_val")
    
    # Expected Cumulative Matrix:
    # Date       | A1        | A2        | Median
    # 2021-01-01 | 10        | 20        | 15.0
    # 2021-01-02 | 15 (10+5) | 20        | 17.5
    # 2021-01-03 | 15        | 25 (20+5) | 20.0
    
    median_series = stats["2021"]["median"]
    assert median_series.iloc[0] == 15.0 # 2021-01-01
    assert median_series.iloc[1] == 17.5 # 2021-01-02
    assert median_series.iloc[2] == 20.0 # 2021-01-03
