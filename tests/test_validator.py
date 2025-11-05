import sys
import os
import pytest

# Ensure the parent folder (where validator.py and generate_samples.py live) is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from validator import validate_csv_file, check_filename_format
from generate_samples import generate_valid_csv, generate_duplicate_batchids, generate_zero_byte
from pathlib import Path

def test_filename_ok():
    assert check_filename_format("MED_DATA_20230603140104.csv") is None

def test_filename_bad():
    assert check_filename_format("BAD.csv") is not None

def test_valid_csv(tmp_path):
    p = tmp_path / "valid.csv"
    generate_valid_csv(p, rows=3)
    assert validate_csv_file(str(p)) == []

def test_zero_byte(tmp_path):
    p = tmp_path / "zero.csv"
    generate_zero_byte(p)
    errs = validate_csv_file(str(p))
    assert any("Zero-byte" in e for e in errs)

def test_duplicate_batch(tmp_path):
    p = tmp_path / "dupe.csv"
    generate_duplicate_batchids(p)
    errs = validate_csv_file(str(p))
    assert any("Duplicate batch_id" in e for e in errs)
