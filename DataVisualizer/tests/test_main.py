"""
Unit and integration tests for the main.py entry point.
"""

from unittest.mock import patch, MagicMock
from main import main

def test_main_execution_non_anonymized():
    # Set up arguments for calling main
    # sys.argv will point to test_data as the data directory
    test_args = ["main.py", "test_data"]
    
    with patch("sys.argv", test_args), \
         patch("main.DataPlotter") as mock_plotter_cls:
        
        mock_plotter = MagicMock()
        mock_plotter_cls.return_value = mock_plotter
        
        main()
        
        # Verify that DataPlotter was initialized with output_dir="plots"
        mock_plotter_cls.assert_called_with("plots")
        
        # Verify that plot_author_cumulative_commits was called
        assert mock_plotter.plot_author_cumulative_commits.called
        
        # Verify call parameters: anonymize_dates should be False
        args, kwargs = mock_plotter.plot_author_cumulative_commits.call_args
        assert kwargs["anonymize_dates"] is False

def test_main_execution_anonymized():
    test_args = ["main.py", "test_data", "--anonymize"]
    
    with patch("sys.argv", test_args), \
         patch("main.DataPlotter") as mock_plotter_cls:
        
        mock_plotter = MagicMock()
        mock_plotter_cls.return_value = mock_plotter
        
        main()
        
        # Verify that plot_author_cumulative_commits was called
        assert mock_plotter.plot_author_cumulative_commits.called
        
        # Verify anonymize_dates is True
        args, kwargs = mock_plotter.plot_author_cumulative_commits.call_args
        assert kwargs["anonymize_dates"] is True
        assert "Team_" in kwargs["filename_prefix"]
