"""
Unit tests for checking dataset ingestion and CSV loading.
Tests DataIngestor matching pattern logic and file reading.
"""

import pytest
import pandas as pd
from src.ingestor import DataIngestor

@pytest.fixture
def test_data_dir():
    """
    Returns the path to the test dataset directory relative to the workspace.
    """
    return "test_data"

def test_ingest_commits(test_data_dir):
    """
    Verifies loading commit log CSVs and parses standard fields.
    """
    ingestor = DataIngestor(test_data_dir)
    df = ingestor.ingest_type("commits")
    
    assert not df.empty
    assert "year" in df.columns
    assert "team_name" in df.columns
    assert (df["year"] == "2021").all()
    assert (df["team_name"] == "test-team").all()
    assert "COMMITID" in df.columns

def test_ingest_ast(test_data_dir):
    """
    Verifies AST CSV reports load properly and feature correct element types.
    """
    ingestor = DataIngestor(test_data_dir)
    df = ingestor.ingest_type("ast")
    
    assert not df.empty
    assert "ELEMENTTYPE" in df.columns
    assert "year" in df.columns

def test_ingest_invalid_type(test_data_dir):
    """
    Ensures requesting an invalid data type returns an empty DataFrame.
    """
    ingestor = DataIngestor(test_data_dir)
    df = ingestor.ingest_type("non_existent")
    
    assert df.empty

def test_extract_metadata():
    """
    Tests filename regex metadata parsing logic for standard patterns.
    """
    ingestor = DataIngestor("data")
    
    # Test real-world pattern
    meta = ingestor._extract_metadata("2021-team-01-ast.csv")
    assert meta["year"] == "2021"
    assert meta["team_name"] == "team-01"
    assert meta["data_type"] == "ast"

def test_ingest_deadlines(tmp_path):
    """
    Checks loading milestones/deadlines from CSV and verifies date formatting.
    """
    # Create a temporary deadlines.csv
    d = tmp_path / "deadlines.csv"
    d.write_text("Year,deadline 1,deadline 2\n2021,27/09/2021,22/10/2021")
    
    ingestor = DataIngestor(str(tmp_path))
    df = ingestor.ingest_deadlines(str(d))
    
    assert not df.empty
    assert df.iloc[0]["Year"] == "2021"
    assert pd.api.types.is_datetime64_any_dtype(df["deadline 1"])
    assert df.iloc[0]["deadline 1"].day == 27
    
    # Test test pattern
    meta = ingestor._extract_metadata("test_loc.csv")
    assert meta["year"] == "2021"
    assert meta["team_name"] == "test-team"
    assert meta["data_type"] == "loc"

def test_ingest_deadlines_dynamic(tmp_path):
    """
    Checks that ingest_deadlines can dynamically load and parse any number of deadline columns.
    """
    d = tmp_path / "deadlines_dynamic.csv"
    d.write_text("Year,deadline 1,deadline 2,deadline 3,deadline 4\n2021,27/09/2021,22/10/2021,05/11/2021,19/11/2021")
    
    ingestor = DataIngestor(str(tmp_path))
    df = ingestor.ingest_deadlines(str(d))
    
    assert not df.empty
    assert df.iloc[0]["Year"] == "2021"
    for i in range(1, 5):
        col = f"deadline {i}"
        assert col in df.columns
        assert pd.api.types.is_datetime64_any_dtype(df[col])
        assert df.iloc[0][col].month == (9 if i == 1 else 10 if i == 2 else 11)
