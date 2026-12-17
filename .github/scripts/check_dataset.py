"""Validate CSV structure and compare model counts without contacting GSMArena."""
import csv
from collections import Counter
from pathlib import Path


def models(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if header[:3] != ["Brand", "Model Name", "Model Image"]:
            raise ValueError(f"{path}: unexpected or missing identity columns")
        counts = Counter()
        for row in reader:
            if len(row) != len(header) or not all(cell.strip() for cell in row[:2]):
                raise ValueError(f"{path}:{reader.line_num}: invalid row")
            counts[tuple(row[:2])] += 1
        if not counts:
            raise ValueError(f"{path}: no data rows")
        return counts


def main():
    combined = models(Path("gsm_arena_full_dataset.csv"))
    files = sorted(Path("brands").glob("*.csv"))
    by_brand = Counter()
    for path in files:
        by_brand.update(models(path))
    if combined != by_brand:
        raise SystemExit(
            f"Model counts differ: {(combined - by_brand).total()} only in combined CSV, "
            f"{(by_brand - combined).total()} only in brand files"
        )
    print(f"Matched {combined.total()} rows across {len(files)} brand files")


if __name__ == "__main__":
    main()
