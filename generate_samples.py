# tools/generate_samples.py
import csv
from pathlib import Path
from random import uniform, randint, choice
from datetime import datetime

HEADER = ["batch_id", "timestamp"] + [f"reading{i}" for i in range(1, 11)]

def generate_valid_csv(path: Path, rows=10):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        for i in range(rows):
            batch_id = str(randint(1, 999999))
            ts = "14:01:04"
            readings = [f"{uniform(0, 9.999):.3f}" for _ in range(10)]
            writer.writerow([batch_id, ts] + readings)

def generate_zero_byte(path: Path):
    path.touch()  # zero-byte

def generate_bad_filename(dir: Path):
    # create a file with wrong name
    p = dir / "BADNAME_20230101.csv"
    generate_valid_csv(p)

def generate_duplicate_batchids(path: Path):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerow(["55", "14:01:04"] + [f"{uniform(0, 9.9):.3f}" for _ in range(10)])
        writer.writerow(["55", "14:01:05"] + [f"{uniform(0, 9.9):.3f}" for _ in range(10)])  # duplicate

# Use these functions to produce test files in a local `sample_data` folder.
if __name__ == "__main__":
    out = Path("sample_data")
    out.mkdir(exist_ok=True)
    generate_valid_csv(out / "MED_DATA_20230603140104.csv")
    generate_zero_byte(out / "MED_DATA_20230603140105.csv")
    generate_duplicate_batchids(out / "MED_DATA_20230603140106.csv")
