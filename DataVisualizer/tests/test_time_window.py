"""
Unit tests for verifying time-window offsets filtering.
Confirms DataProcessor correctly slices datasets chronologically from the initial record.
"""

import pandas as pd
from src.processor import DataProcessor
from datetime import datetime, timedelta

def test_filter_by_time_window():
    """
    Ensures that records beyond the target duration (e.g. 2 days)
    since the first commit date are filtered out correctly.
    """
    base_time = datetime(2021, 1, 1, 10, 0, 0)
    data = {
        "AUTHORDATE": [
            base_time,
            base_time + timedelta(hours=24),
            base_time + timedelta(days=2),
            base_time + timedelta(days=2, hours=1), # Should be filtered out
            base_time + timedelta(days=3)          # Should be filtered out
        ]
    }
    df = pd.DataFrame(data)
    
    # Filter for 2 days
    filtered_df = DataProcessor.filter_by_time_window(df, days=2)
    
    assert len(filtered_df) == 3
    assert filtered_df["AUTHORDATE"].max() == base_time + timedelta(days=2)
    assert base_time + timedelta(days=3) not in filtered_df["AUTHORDATE"].values

def test_filter_by_time_window_empty():
    """
    Verifies that filtering an empty dataframe returns an empty dataframe.
    """
    df = pd.DataFrame()
    filtered_df = DataProcessor.filter_by_time_window(df, days=2)
    assert filtered_df.empty
