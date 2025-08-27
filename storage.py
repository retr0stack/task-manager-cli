import os
import pandas as pd
from typing import List
from utilities import FILENAME, TASKS_COLUMNS

def load_tasks_df() -> pd.DataFrame:
    if os.path.exists(FILENAME):
        try:
            df = pd.read_json(FILENAME)
        except ValueError:
            df = pd.DataFrame(columns=TASKS_COLUMNS)
    else:
        df = pd.DataFrame(columns=TASKS_COLUMNS)

    for col in TASKS_COLUMNS:
        if col not in df.columns:
            df[col] = None
    return normalize_ids(df[TASKS_COLUMNS])

def save_tasks_df(df: pd.DataFrame) -> None:
    if "due" in df.columns:
        df["due"] = df["due"].apply(lambda d: str(d) if pd.notna(d) and d != "" else None)
    df.to_json(FILENAME, orient="records", indent=2)

def normalize_ids(df: pd.DataFrame) -> pd.DataFrame:
    df = df.reset_index(drop=True)
    df["id"] = range(1, len(df) + 1)
    return df
