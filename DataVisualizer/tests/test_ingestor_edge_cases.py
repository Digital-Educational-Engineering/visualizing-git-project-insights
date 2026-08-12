"""
Robustness and edge case unit tests for DataIngestor.
Checks non-existent deadlines, file skipping (zero size), malformed CSVs, and metadata parsing failure.
"""

from src.ingestor import DataIngestor

def test_ingest_deadlines_non_existent():
    # Calling ingest_deadlines on missing path returns empty DataFrame
    ingestor = DataIngestor("data")
    df = ingestor.ingest_deadlines("data/non_existent_deadlines.csv")
    assert df.empty

def test_extract_metadata_invalid_filename():
    # Returns None for invalid file patterns
    ingestor = DataIngestor("data")
    assert ingestor._extract_metadata("invalid-name-format.txt") is None
    assert ingestor._extract_metadata("2021-team.csv") is None  # missing type suffix (no second hyphen)

def test_ingest_type_skips_empty_files(tmp_path):
    # Set up a directory with an empty CSV and a valid CSV
    empty_file = tmp_path / "2021-team-01-commits.csv"
    empty_file.write_text("")  # zero-size file
    
    valid_file = tmp_path / "2021-team-02-commits.csv"
    valid_file.write_text("COMMITID,AUTHORNAME\nc123,Alice")
    
    ingestor = DataIngestor(str(tmp_path))
    df = ingestor.ingest_type("commits")
    
    # Empty file should be skipped, only valid file ingested
    assert not df.empty
    assert len(df) == 1
    assert df.iloc[0]["team_name"] == "team-02"

def test_ingest_type_handles_corrupt_csv(tmp_path, capsys):
    # Set up a directory with a corrupt CSV
    corrupt_file = tmp_path / "2021-team-01-commits.csv"
    # Write binary garbage to cause a decoding or parsing error
    corrupt_file.write_bytes(b"\x00\xff\x00\xff\x00\xff")
    
    ingestor = DataIngestor(str(tmp_path))
    df = ingestor.ingest_type("commits")
    
    # Should catch exception, log the error, and return empty df
    assert df.empty
    captured = capsys.readouterr()
    assert "Error loading" in captured.out
