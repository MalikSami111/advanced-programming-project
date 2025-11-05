import csv
from pathlib import Path
from random import uniform, randint

HEADER = ["batch_id", "timestamp"] + [f"reading{i}" for i in range(1, 11)]

def generate_valid_csv(path: Path, rows=10):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        for _ in range(rows):
            batch_id = str(randint(1, 999999))
            ts = "14:01:04"
            readings = [f"{uniform(0, 9.999):.3f}" for _ in range(10)]
            writer.writerow([batch_id, ts] + readings)

def generate_zero_byte(path: Path):
    path.touch()

def generate_duplicate_batchids(path: Path):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerow(["55", "14:01:04"] + [f"{uniform(0, 9.9):.3f}" for _ in range(10)])
        writer.writerow(["55", "14:01:05"] + [f"{uniform(0, 9.9):.3f}" for _ in range(10)])

if __name__ == "__main__":
    output_dir = Path("sample_data")
    output_dir.mkdir(exist_ok=True)

    generate_valid_csv(output_dir / "MED_DATA_20230603140104.csv")
    generate_zero_byte(output_dir / "MED_DATA_20230603140105.csv")
    generate_duplicate_batchids(output_dir / "MED_DATA_20230603140106.csv")

    print("✅ Sample CSV files generated in:", output_dir.resolve())
