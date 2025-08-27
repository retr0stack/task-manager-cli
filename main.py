import pandas as pd
import typer
from datetime import datetime

from task import Task
from storage import load_tasks_df, save_tasks_df, normalize_ids
from utilities import DATE_FMT, ALLOWED_FIELDS, PRIORITY_ORDER, validate_id

app = typer.Typer(add_completion=False, help="Task Manager CLI")


@app.command("show-all")
def show_all() -> None:
    """Show all tasks."""
    df = load_tasks_df()
    if df.empty:
        typer.echo("No tasks found")
        return
    typer.echo(df)


@app.command("add")
def add(
    title: str = typer.Option(..., prompt=True, help="Task title"),
    description: str = typer.Option("", prompt="Description (optional)", help="Task description"),
    priority: str = typer.Option("medium", prompt=True, case_sensitive=False, help="Priority"),
    due: str = typer.Option("", prompt="Deadline (YYYY-MM-DD, optional)", help="Due date in YYYY-MM-DD format"),
) -> None:
    """Add a new task."""
    df = load_tasks_df()
    due_str = None

    if priority.lower() not in PRIORITY_ORDER:
        typer.echo("Priority must be one of: high, medium, low")
        raise typer.Exit(code=1)

    if due:
        try:
            due_str = datetime.strptime(due, DATE_FMT).date().__str__()
        except ValueError:
            typer.echo("Invalid date. Saving without deadline.")

    new_task = Task(
        id=len(df) + 1,
        title=title.strip(),
        description=description.strip(),
        priority=priority.lower().strip(),
        due=due_str,
        done=False,
    )

    df = pd.concat([df, pd.DataFrame([new_task.to_dict()])], ignore_index=True)
    df = normalize_ids(df)
    save_tasks_df(df)
    typer.echo(f"Task added: {title}")


@app.command("complete")
def complete(task_id: int = typer.Argument(..., help="Task ID to mark as done")) -> None:
    """Mark a task as completed."""
    df = load_tasks_df()
    if not validate_id(df, task_id):
        raise typer.Exit(code=1)
    df.loc[df["id"] == task_id, "done"] = True
    save_tasks_df(df)
    typer.echo(f"Task #{task_id} marked as completed.")


@app.command("delete")
def delete(task_id: int = typer.Argument(..., help="Task ID to delete")) -> None:
    """Delete a task and renumber IDs."""
    df = load_tasks_df()
    if not validate_id(df, task_id):
        raise typer.Exit(code=1)
    df = df[df["id"] != task_id]
    df = normalize_ids(df)
    save_tasks_df(df)
    typer.echo(f"Task #{task_id} has been deleted.")


@app.command("sort-priority")
def sort_priority() -> None:
    """Show tasks sorted by priority (high → medium → low) and save to file."""
    df = load_tasks_df()
    if df.empty:
        typer.echo("No tasks found")
        return
    df = df.copy()
    df["priority_order"] = df["priority"].map(PRIORITY_ORDER).fillna(3)
    df_sorted = df.sort_values(by="priority_order").drop(columns=["priority_order"])
    typer.echo(df_sorted)
    df_sorted.to_json("tasks_sorted_by_priority.json", orient="records", indent=2)


@app.command("sort-due")
def sort_due() -> None:
    """Show tasks sorted by due date (earliest first) and save to file."""
    df = load_tasks_df()
    if df.empty:
        typer.echo("No tasks found")
        return
    df = df.copy()
    df["due"] = pd.to_datetime(df["due"], errors="coerce")
    df_sorted = df.sort_values(by="due", na_position="last")
    typer.echo(df_sorted)
    df_sorted.to_json("tasks_sorted_by_due.json", orient="records", indent=2, date_format="iso")


@app.command("search")
def search(keyword: str = typer.Argument(..., help="Keyword to search in title/description")) -> None:
    """Search tasks by keyword."""
    df = load_tasks_df()
    if df.empty:
        typer.echo("No tasks found")
        return
    key = keyword.casefold()
    mask = (
        df["title"].str.casefold().str.contains(key, na=False)
        | df["description"].str.casefold().str.contains(key, na=False)
    )
    results = df[mask]
    if results.empty:
        typer.echo(f"No tasks found matching '{keyword}'")
    else:
        typer.echo(results)


@app.command("edit")
def edit(
    task_id: int = typer.Argument(..., help="Task ID to edit"),
    field: str = typer.Argument(..., help="Field to edit: title, description, priority, due, done"),
    value: str = typer.Argument(..., help="New value"),
) -> None:
    """Edit a single field on a task."""
    df = load_tasks_df()
    if not validate_id(df, task_id):
        raise typer.Exit(code=1)

    fld = field.strip().lower()
    if fld not in ALLOWED_FIELDS:
        typer.echo("Invalid field. Allowed: title, description, priority, due, done")
        raise typer.Exit(code=1)

    if fld == "priority":
        if value.lower() not in PRIORITY_ORDER:
            typer.echo("Priority must be one of: high, medium, low")
            raise typer.Exit(code=1)
        new_value = value.lower().strip()
    elif fld == "due":
        try:
            new_value = datetime.strptime(value, DATE_FMT).date().__str__()
        except ValueError:
            typer.echo("Invalid date format, expected YYYY-MM-DD")
            raise typer.Exit(code=1)
    elif fld == "done":
        new_value = value.lower() in {"yes", "y", "true", "1"}
    else:
        new_value = value

    df.loc[df["id"] == task_id, fld] = new_value
    save_tasks_df(df)
    typer.echo(f"Task #{task_id} updated.")


if __name__ == "__main__":
    app()
