"""
Clean the raw Excel dataset and save cleaned output for dashboard visualization.
"""
import sys
import os
from pathlib import Path

# Add clean to path
sys.path.append(str(Path(__file__).parent.parent / "clean"))
from data_processing import process_and_save

DEFAULT_DATASET = Path("../data/placement_raw_1000_uncleaned.xlsx")
OUTPUT_CSV = Path("../data/placement_cleaned_for_R.csv")

if not DEFAULT_DATASET.exists():
    print(f"Dataset not found: {DEFAULT_DATASET}")
    exit(1)

print(f"Cleaning dataset: {DEFAULT_DATASET}")
df = process_and_save(str(DEFAULT_DATASET), str(OUTPUT_CSV))
print(f"Done. Cleaned rows: {len(df)}")
print(f"Output written to: {OUTPUT_CSV} and {str(OUTPUT_CSV).replace('.csv', '.xlsx')}")