"""
Unit tests for verifying plot formatting, limits, deadlines, and shading.
Utilizes unit test mocks to patch matplotlib/seaborn operations.
"""

import shutil
from pathlib import Path

import pytest
import pandas as pd
from src.plotter import DataPlotter
from unittest.mock import patch
from datetime import datetime


@pytest.fixture(autouse=True)
def clean_test_plots_dir():
    """Remove any leftover plot artifacts before and after plotter tests."""
    output_dir = Path("test_plots")
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    yield
    if output_dir.exists():
        shutil.rmtree(output_dir)

@pytest.fixture
def sample_df():
    """
    Returns a mock Pandas DataFrame representing basic commit records
    for testing plotter bounds and rendering parameters.
    """
    data = {
        "unique_team_id": ["2021_T1", "2021_T1"],
        "unique_id": ["A1", "A1"],
        "AUTHORDATE": [datetime(2021, 1, 10), datetime(2021, 1, 11)],
        "team_name": ["T1", "T1"]
    }
    df = pd.DataFrame(data)
    df["date"] = df["AUTHORDATE"].dt.date
    return df

@patch("matplotlib.pyplot.xlim")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_xlim_buffer(mock_close, mock_savefig, mock_xlim, sample_df):
    """
    Verifies that the line plots generated have an x-axis left margin buffer of 2 days.
    """
    plotter = DataPlotter(output_dir="test_plots")
    
    # Test for plot_commits_over_time
    plotter.plot_commits_over_time(sample_df, "2021_T1")
    
    # Verify xlim was called
    assert mock_xlim.called
    args, kwargs = mock_xlim.call_args
    
    # Expected: min_date - 2 days
    expected_start = sample_df["date"].min() - pd.Timedelta(days=2)
    assert kwargs["left"] == expected_start

@patch("matplotlib.pyplot.xlim")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plot_author_cumulative_commits_xlim(mock_close, mock_savefig, mock_xlim, sample_df):
    """
    Ensures that student cumulative commit plots feature the same x-axis left margin buffer of 2 days.
    """
    plotter = DataPlotter(output_dir="test_plots")
    
    plotter.plot_author_cumulative_commits(sample_df, "2021_T1")
    
    assert mock_xlim.called
    args, kwargs = mock_xlim.call_args
    expected_start = sample_df["date"].min() - pd.Timedelta(days=2)
    assert kwargs["left"] == expected_start

@patch("matplotlib.pyplot.axvline")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_deadlines(mock_close, mock_savefig, mock_axvline, sample_df):
    """
    Validates that deadlines are overlayed as vertical markers with correct positions and dashed styles.
    """
    plotter = DataPlotter(output_dir="test_plots")
    deadlines = [datetime(2021, 1, 10), datetime(2021, 1, 15)]
    
    plotter.plot_commits_over_time(sample_df, "2021_T1", deadlines=deadlines)
    
    # Verify axvline was called for both deadlines
    assert mock_axvline.call_count == 2
    # Verify first call x coordinate and linestyle
    args1, kwargs1 = mock_axvline.call_args_list[0]
    assert kwargs1["x"] == deadlines[0].date()
    assert kwargs1["linestyle"] == ':'
    
    # Verify second call has different linestyle
    args2, kwargs2 = mock_axvline.call_args_list[1]
    assert kwargs2["linestyle"] == '--'

@patch("seaborn.lineplot")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plot_author_cumulative_commits_student_legend(mock_close, mock_savefig, mock_lineplot, sample_df):
    """
    Verifies mapped anonymized student labels (e.g. Student 1) are passed correctly to seaborn lineplot.
    """
    plotter = DataPlotter(output_dir="test_plots")
    
    # Add a second author to test mapping
    sample_df.loc[2] = ["2021_T1", "A2", datetime(2021, 1, 10), "T1", sample_df.loc[0, "date"]]
    
    plotter.plot_author_cumulative_commits(sample_df, "2021_T1")
    
    # Verify lineplot was called with student_label for hue and style
    assert mock_lineplot.called
    args, kwargs = mock_lineplot.call_args
    assert kwargs["hue"] == "student_label"
    assert kwargs["style"] == "student_label"
    assert kwargs["markers"] is True
    
    # Verify the dataframe passed to lineplot has the correct mapped values
    plot_data = kwargs["data"]
    assert "student_label" in plot_data.columns
    assert "Student 1" in plot_data["student_label"].values
    assert "Student 2" in plot_data["student_label"].values

@patch("matplotlib.pyplot.xlim")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_right_limit_buffer(mock_close, mock_savefig, mock_xlim, sample_df):
    """
    Verifies that right_limit arguments restrict the x-axis maximum boundary properly.
    """
    plotter = DataPlotter(output_dir="test_plots")
    deadline = pd.Timestamp("2021-01-20")
    
    plotter.plot_commits_over_time(sample_df, "2021_T1", right_limit=deadline)
    
    # Verify xlim was called for the right bound
    right_limit_calls = [call for call in mock_xlim.call_args_list if "right" in call.kwargs]
    assert len(right_limit_calls) > 0
    
    # Expected: deadline + 2 days
    expected_end = deadline.date() + pd.Timedelta(days=2)
    assert right_limit_calls[0].kwargs["right"] == expected_end

@patch("matplotlib.pyplot.title")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_metric_name(mock_close, mock_savefig, mock_title, sample_df):
    """
    Ensures that metric column names are correctly reflected in the title tags.
    """
    plotter = DataPlotter(output_dir="test_plots")
    
    # Add a dummy metric col
    sample_df["loc_changed"] = [10, 20]
    
    plotter.plot_commits_over_time(sample_df, "2021_T1", metric_col="loc_changed", metric_name="LOC")
    
    assert mock_title.called
    args, kwargs = mock_title.call_args
    assert "LOC" in args[0]

@patch("matplotlib.pyplot.fill_between")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_shading(mock_close, mock_savefig, mock_fill_between, sample_df):
    """
    Ensures that std deviation bands are shaded twice (representing 1-SD and 2-SD levels).
    """
    plotter = DataPlotter(output_dir="test_plots")
    
    # Create fake mean and std
    dates = pd.date_range("2021-01-10", periods=2).date
    mean_series = pd.Series([1.0, 2.0], index=dates)
    std_series = pd.Series([0.5, 0.5], index=dates)
    
    plotter.plot_author_cumulative_commits(sample_df, "2021_T1", mean_series=mean_series, std_series=std_series)
    
    # fill_between should be called twice (1 SD and 2 SD)
    assert mock_fill_between.call_count == 2

@patch("matplotlib.pyplot.xlim")
@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_anonymize_dates(mock_close, mock_savefig, mock_xlim, sample_df):
    """
    Verifies that when anonymize_dates is enabled, xlim left boundary is -2 (integers)
    rather than a calendar date.
    """
    plotter = DataPlotter(output_dir="test_plots")
    plotter.plot_commits_over_time(sample_df, "2021_T1", anonymize_dates=True)
    
    assert mock_xlim.called
    args, kwargs = mock_xlim.call_args
    assert kwargs["left"] == -2

@patch("matplotlib.pyplot.savefig")
@patch("matplotlib.pyplot.close")
def test_plotter_filename_prefix(mock_close, mock_savefig, sample_df):
    """
    Ensures that when filename_prefix is provided, the output file uses it instead of unique_team_id.
    """
    plotter = DataPlotter(output_dir="test_plots")
    plotter.plot_commits_over_time(sample_df, "2021_T1", filename_prefix="Team_99")
    
    assert mock_savefig.called
    args, kwargs = mock_savefig.call_args
    assert "Team_99" in str(args[0])
    assert "2021_T1" not in str(args[0])
