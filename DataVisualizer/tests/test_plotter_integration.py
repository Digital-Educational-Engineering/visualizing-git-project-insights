"""
Integration tests for DataPlotter.
Verifies that PNG files are physically written to the output directory
with non-zero size, validating correct interaction with matplotlib and seaborn.
"""

import pytest
import pandas as pd
from datetime import datetime
from src.plotter import DataPlotter

@pytest.fixture
def test_df():
    data = {
        "unique_team_id": ["2021_T1"] * 3,
        "unique_id": ["2021_T1_A1", "2021_T1_A2", "2021_T1_A1"],
        "AUTHORDATE": [
            pd.Timestamp("2021-01-01 10:00:00", tz="UTC"),
            pd.Timestamp("2021-01-02 11:00:00", tz="UTC"),
            pd.Timestamp("2021-01-03 12:00:00", tz="UTC")
        ],
        "team_name": ["T1"] * 3,
        "year": ["2021"] * 3,
        "loc_changed": [10, 20, 30]
    }
    df = pd.DataFrame(data)
    df["date"] = df["AUTHORDATE"].dt.date
    return df

def test_plotter_physical_file_creation(test_df, tmp_path):
    plotter = DataPlotter(output_dir=str(tmp_path))
    
    # 1. Test plot_author_commits
    plotter.plot_author_commits(test_df, "2021_T1")
    expected_file1 = tmp_path / "2021_T1_author_commits.png"
    assert expected_file1.exists()
    assert expected_file1.stat().st_size > 0
    
    # 2. Test plot_commits_over_time
    deadlines = [datetime(2021, 1, 2), datetime(2021, 1, 4)]
    plotter.plot_commits_over_time(test_df, "2021_T1", deadlines=deadlines)
    expected_file2 = tmp_path / "2021_T1_commits_over_time.png"
    assert expected_file2.exists()
    assert expected_file2.stat().st_size > 0
    
    # 3. Test plot_author_cumulative_commits
    median = pd.Series([1.0, 2.0, 3.0], index=[datetime(2021, 1, 1).date(), datetime(2021, 1, 2).date(), datetime(2021, 1, 3).date()])
    plotter.plot_author_cumulative_commits(test_df, "2021_T1", median_series=median)
    expected_file3 = tmp_path / "2021_T1_author_cumulative_growth.png"
    assert expected_file3.exists()
    assert expected_file3.stat().st_size > 0
