"""
Clean the raw Excel dataset and save cleaned output for dashboard visualization.
"""
import os
from dashboard.cleaning import process_and_save # type: ignore

DEFAULT_DATASET = r"data/placement_raw_1000_uncleaned.xlsx"
OUTPUT_CSV = "data/placement_cleaned_export.csv"

if not os.path.exists(DEFAULT_DATASET):
    print(f"Dataset not found: {DEFAULT_DATASET}")
    exit(1)

print(f"Cleaning dataset: {DEFAULT_DATASET}")
df = process_and_save(DEFAULT_DATASET, OUTPUT_CSV)
print(f"Done. Cleaned rows: {len(df)}")
print(f"Output written to: {OUTPUT_CSV} and {OUTPUT_CSV.replace('.csv', '.xlsx')}")
