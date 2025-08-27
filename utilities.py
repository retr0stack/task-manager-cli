from typing import List, Dict
import typer
import pandas as pd

FILENAME: str = "tasks.json"
TASKS_COLUMNS: List[str] = ["id", "title", "description", "priority", "due", "done"]
DATE_FMT: str = "%Y-%m-%d"
ALLOWED_FIELDS = {"title", "description", "priority", "due", "done"}
PRIORITY_ORDER: Dict[str, int] = {"high": 0, "medium": 1, "low": 2}

def validate_id(df: pd.DataFrame, task_id: int) -> bool:
    existing_ids = df["id"].dropna().astype(int).tolist()
    if task_id not in existing_ids:
        typer.echo(f"Task #{task_id} not found. Existing IDs: {existing_ids}")
        return False
    return True