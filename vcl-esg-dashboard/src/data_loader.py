from pathlib import Path
import pandas as pd

REQUIRED = ["record_id", "site", "indicator", "activity", "source_document", "period",
            "entered_by", "verified_by", "value_type", "value", "unit"]
DATA = Path(__file__).resolve().parent.parent / "data" / "source_records.csv"


def load_records() -> pd.DataFrame:
    df = pd.read_csv(DATA, keep_default_na=False)
    problems = validate(df)
    if problems:
        raise ValueError("Source records failed validation: " + "; ".join(problems))
    df["verified_by"] = df["verified_by"].replace("", "Unverified")
    return df


def validate(df: pd.DataFrame) -> list[str]:
    out = []
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        return [f"missing columns {missing}"]
    if df["record_id"].duplicated().any():
        out.append("duplicate record_id")
    if not set(df["value_type"]) <= {"Actual", "Estimate"}:
        out.append("value_type must be Actual or Estimate")
    return out
