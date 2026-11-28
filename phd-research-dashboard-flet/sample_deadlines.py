"""Upgrade identifiable sample deadlines without changing research records."""

from datetime import date

REVISION = 2027
SAMPLES = (
    ("due-1", "Literature review draft", "2026-03-15", "2027-03-15", 12),
    ("due-2", "Methodology outline", "2026-05-01", "2027-05-01", 26),
    ("due-3", "Supervisory progress review", "2026-09-30", "2027-09-30", 41),
    ("due-4", "Final thesis submission", "2026-12-15", "2027-12-15", None),
)


def upgrade_sample_deadlines(data: dict) -> bool:
    if data.get("sampleDeadlineRevision") == REVISION:
        return False

    def days_between(later, earlier):
        return (date.fromisoformat(later) - date.fromisoformat(earlier)).days

    meeting = next((
        row for row in data["meetings"]
        if row["id"] == "meeting-1" and row["supervisor"] == "Sample supervisor"
    ), None)
    deadlines = {row["id"]: row for row in data["deadlines"]}
    candidates = [
        deadlines.get(key) for key, name, *_ in SAMPLES[:3]
        if key in deadlines and deadlines[key]["title"] == name
    ]
    original_relative_group = (
        len(candidates) == 3
        and days_between(candidates[1]["date"], candidates[0]["date"]) == 14
        and days_between(candidates[2]["date"], candidates[0]["date"]) == 29
    )
    matched_first_three = 0
    for key, name, old_date, new_date, offset in SAMPLES:
        row = deadlines.get(key)
        if row is None or (key != "due-4" and row["title"] != name):
            continue
        relative_date = offset is not None and (
            original_relative_group
            or (meeting and days_between(row["date"], meeting["date"]) == offset + 4)
        )
        if row["date"] not in (old_date, new_date) and not relative_date:
            continue
        row["date"] = new_date
        if offset is not None:
            matched_first_three += 1

    if matched_first_three == 3 and "due-4" not in deadlines:
        key, name, _, new_date, _ = SAMPLES[3]
        data["deadlines"].append({"id": key, "title": name, "date": new_date, "done": False})
    data["sampleDeadlineRevision"] = REVISION
    return True
