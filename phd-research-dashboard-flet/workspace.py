"""Workspace schema, calculations, JSON persistence, and CSV export."""

from collections import Counter
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from uuid import uuid4

from filelock import FileLock

from sample_deadlines import REVISION, upgrade_sample_deadlines


STATUSES = ("To Read", "Reading", "Read", "Cited")
# Saved display theme. Mode is "light", "dark" or "system"; accent is one of
# ACCENT_NAMES below. Both are stored as plain top-level keys in workspace.json,
# next to "language", so old workspaces without them keep the original look.
THEME_MODES = ("light", "dark", "system")
ACCENT_NAMES = ("Purple", "Teal", "Blue", "Green", "Rose", "Sunset")
DEFAULT_THEME_MODE = "light"
DEFAULT_THEME_ACCENT = "Purple"
THEMES = ("Diagnosis", "Imaging", "Clinical Prediction", "Ethics & Bias", "Deployment")
GAP_STATUSES = ("Open", "Investigating", "Addressed")


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    kind: str = "text"
    required: bool = False
    options: tuple[str, ...] = ()


FIELDS = {
    "papers": (
        Field("title", "Paper title", required=True),
        Field("author", "Author", required=True),
        Field("year", "Year", "year", required=True),
        Field("journal", "Journal"),
        Field("theme", "Theme", "theme", required=True),
        Field("method", "Method"),
        Field("finding", "Key finding", "notes"),
        Field("relevance", "Relevance", "notes"),
        Field("status", "Status", "choice", options=STATUSES),
    ),
    "chapters": (
        Field("title", "Chapter title", required=True),
        Field("target", "Target words", "count", required=True),
        Field("actual", "Words written", "count", required=True),
    ),
    "gaps": (
        Field("title", "Gap title", required=True),
        Field("theme", "Theme", "theme", required=True),
        Field("status", "Status", "choice", options=GAP_STATUSES),
        Field("evidence", "Evidence or limitation", "notes"),
        Field("opportunity", "Research opportunity", "notes"),
    ),
    "meetings": (
        Field("supervisor", "Supervisor", required=True),
        Field("date", "Meeting date", "date", required=True),
        Field("notes", "Meeting notes", "notes"),
        Field("actions", "Follow-up actions", "notes"),
    ),
    "deadlines": (
        Field("title", "Milestone", required=True),
        Field("date", "Due date", "date", required=True),
    ),
}

CSV_COLUMNS = {
    "papers": (
        ("author", "Author"), ("year", "Year"), ("title", "Title"),
        ("journal", "Journal"), ("theme", "Theme"), ("method", "Method"),
        ("finding", "Key finding"), ("relevance", "Relevance"), ("status", "Status"),
    ),
    "chapters": (("title", "Chapter"), ("target", "Target words"), ("actual", "Words written")),
    "gaps": (
        ("title", "Gap"), ("theme", "Theme"), ("evidence", "Evidence"),
        ("opportunity", "Opportunity"), ("status", "Status"),
    ),
    "meetings": (
        ("date", "Date"), ("supervisor", "Supervisor"), ("notes", "Notes"),
        ("actions", "Follow-up actions"),
    ),
    "deadlines": (("title", "Milestone"), ("date", "Due date"), ("done", "Completed")),
}
EXPORT_NAMES = {
    "papers": "literature-tracker",
    "chapters": "chapter-tracker",
    "gaps": "gap-analysis",
    "meetings": "supervisor-log",
    "deadlines": "deadlines",
}


def default_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.getenv("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        return base / "PhD Research Dashboard"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "PhD Research Dashboard"
    return Path(os.getenv("XDG_DATA_HOME") or (Path.home() / ".local" / "share")) / "phd-research-dashboard"


def sample_workspace(today: date | None = None) -> dict:
    today = today or date.today()
    path = Path(__file__).with_name("sample_data.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    for row in data["meetings"]:
        row["date"] = (today + timedelta(days=row.pop("day_offset"))).isoformat()
    data["sampleDeadlineRevision"] = REVISION
    return data


def field_value(field: Field, value: str) -> str | int:
    """Parse form input and return the JSON representation."""
    cleaned = value.strip()
    if field.required and not cleaned:
        raise ValueError("Enter a value.")
    if field.kind in ("year", "count"):
        if not re.fullmatch(r"[0-9]+", cleaned):
            raise ValueError("Enter a whole number of zero or more.")
        try:
            number = int(cleaned)
        except ValueError:
            raise ValueError("Enter a shorter number.") from None
        if field.kind == "year" and not 1 <= number <= 9999:
            raise ValueError("Enter a year between 1 and 9999.")
        if field.kind == "count" and number > 9_007_199_254_740_991:
            raise ValueError("Enter a smaller word count.")
        return number
    if field.kind == "date":
        try:
            result = date.fromisoformat(cleaned)
            if result.isoformat() != cleaned:
                raise ValueError
            return result.isoformat()
        except ValueError:
            raise ValueError("Use YYYY-MM-DD, such as 2027-01-15.") from None
    if field.kind == "choice" and cleaned not in field.options:
        raise ValueError("Select one of the available options.")
    return cleaned


def validate_workspace(data: object) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    for name, fields in FIELDS.items():
        rows = data.get(name)
        if not isinstance(rows, list):
            raise ValueError(f"Missing or invalid {name} list.")
        ids = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"Invalid row in {name}.")
            row_id = row.get("id")
            if not isinstance(row_id, str) or not row_id or row_id in ids:
                raise ValueError(f"Missing or duplicate record ID in {name}.")
            ids.add(row_id)
            for field in fields:
                raw = row.get(field.key)
                value_type = int if field.kind in ("year", "count") else str
                if type(raw) is not value_type:
                    raise ValueError(f"Invalid {field.label.lower()} in {name}.")
                try:
                    field_value(field, str(raw))
                except ValueError as exc:
                    raise ValueError(f"Invalid {field.label.lower()} in {name}. {exc}") from exc
                if isinstance(raw, str) and raw != raw.strip():
                    raise ValueError(f"Unexpected leading or trailing space in {field.label.lower()}.")
            if name == "deadlines" and type(row.get("done")) is not bool:
                raise ValueError("Invalid deadline completion flag.")
    return data


class WorkspaceStore:
    def __init__(self, directory: Path):
        self.directory = directory.expanduser().resolve()
        self.path = self.directory / "workspace.json"
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(self.path.with_suffix(".lock"), timeout=3)
        with self.lock:
            if self.path.exists():
                self.data = self._read()
                if upgrade_sample_deadlines(self.data):
                    self._write(self.data)
            else:
                self.data = sample_workspace()
                self._write(self.data)

    def _read(self) -> dict:
        return validate_workspace(json.loads(self.path.read_text(encoding="utf-8")))

    def _write(self, data: dict) -> None:
        # Stage in the same directory so replace is atomic on the same filesystem.
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="\n", dir=self.directory,
                prefix=".workspace-", suffix=".tmp", delete=False,
            ) as temp:
                temp_path = Path(temp.name)
                json.dump(data, temp, ensure_ascii=False, indent=2)
                temp.write("\n")
                temp.flush()
                os.fsync(temp.fileno())
            temp_path.replace(self.path)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def save(self, collection: str, values: dict, record_id: str | None = None) -> None:
        with self.lock:
            current = self._read()
            rows = current[collection]
            if record_id is None:
                entry = {"id": uuid4().hex, **values}
                if collection == "deadlines":
                    entry["done"] = False
                rows.append(entry)
            else:
                record = next((row for row in rows if row["id"] == record_id), None)
                if record is None:
                    raise ValueError("This record was deleted in another window.")
                record.update(values)
            self._write(validate_workspace(current))
            self.data = current

    def set_language(self, language: str) -> None:
        with self.lock:
            current = self._read()
            current["language"] = language
            self._write(current)
            self.data = current

    def set_theme(self, mode: str | None = None, accent: str | None = None) -> None:
        """Save the display theme mode and/or accent colour in workspace.json."""
        with self.lock:
            current = self._read()
            if mode is not None:
                if mode not in THEME_MODES:
                    raise ValueError("Unknown theme mode.")
                current["theme_mode"] = mode
            if accent is not None:
                if accent not in ACCENT_NAMES:
                    raise ValueError("Unknown accent colour.")
                current["theme_accent"] = accent
            self._write(current)
            self.data = current

    def theme(self) -> tuple[str, str]:
        """Return the saved (mode, accent), falling back to the original look."""
        mode = self.data.get("theme_mode")
        accent = self.data.get("theme_accent")
        return (
            mode if isinstance(mode, str) and mode in THEME_MODES else DEFAULT_THEME_MODE,
            accent if isinstance(accent, str) and accent in ACCENT_NAMES else DEFAULT_THEME_ACCENT,
        )

    def delete(self, collection: str, record_id: str) -> None:
        with self.lock:
            current = self._read()
            current[collection] = [row for row in current[collection] if row["id"] != record_id]
            self._write(current)
            self.data = current

    def export(self, collection: str, rows: list[dict] | None = None) -> Path:
        filtered = rows is not None
        rows = self.data[collection] if rows is None else rows
        directory = self.directory / "exports"
        directory.mkdir(parents=True, exist_ok=True)
        name = "literature-results" if filtered and collection == "papers" else EXPORT_NAMES[collection]
        columns = CSV_COLUMNS[collection]
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        path = directory / f"{name}-{stamp}.csv"
        with path.open("x", newline="", encoding="utf-8-sig") as output:
            writer = csv.writer(output, quoting=csv.QUOTE_ALL)
            writer.writerow(label for _, label in columns)
            writer.writerows([csv_value(row[key]) for key, _ in columns] for row in rows)
        return path


def csv_value(value: str | int | bool) -> str | int:
    if isinstance(value, bool):
        return str(value).lower()
    # Guard user-entered text against formula evaluation in spreadsheets.
    if isinstance(value, str) and re.match(r"^(?:\s*[=+@-]|[\t\r\n])", value):
        return "'" + value
    return value


def themes_in(papers: list[dict]) -> list[str]:
    return list(dict.fromkeys((*THEMES, *(paper["theme"] for paper in papers))))


def filter_papers(papers: list[dict], query: str = "", status: str = "", theme: str = "") -> list[dict]:
    query = query.strip().casefold()
    return [
        paper for paper in papers
        if (not status or paper["status"] == status)
        and (not theme or paper["theme"] == theme)
        and any(query in str(paper[key]).casefold() for key, _ in CSV_COLUMNS["papers"])
    ]


def paper_counts(papers: list[dict]) -> tuple[Counter, Counter]:
    return Counter(paper["status"] for paper in papers), Counter(paper["theme"] for paper in papers)


def thesis_totals(chapters: list[dict]) -> tuple[int, int, int, float]:
    target = sum(row["target"] for row in chapters)
    actual = sum(row["actual"] for row in chapters)
    return target, actual, max(0, target - actual), actual / target if target else 0


def days_until(iso_date: str, today: date | None = None) -> int:
    return (date.fromisoformat(iso_date) - (today or date.today())).days


def upcoming_deadlines(deadlines: list[dict], today: date | None = None) -> tuple[list[dict], int]:
    today_iso = (today or date.today()).isoformat()
    active = sorted((row for row in deadlines if not row["done"]), key=lambda row: row["date"])
    return [row for row in active if row["date"] >= today_iso], sum(row["date"] < today_iso for row in active)
