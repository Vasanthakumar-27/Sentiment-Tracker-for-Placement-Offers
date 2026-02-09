"""Data loading and cleaning utilities for the Placement Sentiment Tracker."""
from typing import Optional
import pandas as pd


def load_dataset(path: str) -> pd.DataFrame:
    """Load dataset from CSV or Excel."""
    p = str(path)
    if p.lower().endswith(('.xls', '.xlsx')):
        return pd.read_excel(p)
    return pd.read_csv(p)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.drop_duplicates(inplace=True)

    # Ensure columns exist
    for col in ["Student_ID", "Student_Name", "CTC_LPA"]:
        if col not in df.columns:
            df[col] = pd.NA

    # Drop rows missing critical data
    df.dropna(subset=["Student_ID", "Student_Name", "CTC_LPA"], inplace=True)

    # Fill categorical defaults
    for col in ["Job_Domain", "Job_Location", "Offer_Status", "Sentiment_Label", "Emotion_Tag"]:
        if col not in df.columns:
            df[col] = "Unknown"
        else:
            df[col] = df[col].fillna("Unknown")

    # Normalize text columns
    text_cols = [c for c in ["Student_Name", "Job_Domain", "Job_Location", "Offer_Status", "Sentiment_Label", "Emotion_Tag"] if c in df.columns]
    for c in text_cols:
        df[c] = df[c].astype(str).str.strip().str.title()

    # Clean numeric CTC
    def clean_ctc(v):
        try:
            s = str(v).replace(',', '.').strip()
            return round(float(s), 2)
        except Exception:
            return pd.NA

    df["CTC_LPA"] = df["CTC_LPA"].apply(clean_ctc)
    df.dropna(subset=["CTC_LPA"], inplace=True)

    df.reset_index(drop=True, inplace=True)
    return df


def process_and_save(input_path: str, out_csv: str) -> pd.DataFrame:
    df = load_dataset(input_path)
    df = clean_dataframe(df)
    df.to_csv(out_csv, index=False)
    # also save xlsx
    try:
        df.to_excel(out_csv.replace('.csv', '.xlsx'), index=False)
    except Exception:
        pass
    return df
