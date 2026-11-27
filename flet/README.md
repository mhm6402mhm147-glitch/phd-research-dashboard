# PhD Research Dashboard — Flet app

A desktop / mobile app for tracking a PhD literature review and thesis:
20-paper literature tracker, synthesis matrix, gap analysis, chapter
word-count tracker, supervisor log and deadlines.

## How to run

```bash
cd flet
pip install -r requirements.txt
flet run main.py
```

Or without the Flet CLI:

```bash
python main.py
```

Requires Python 3.10+ and Flet 1.1.4 (pinned in `requirements.txt`).

## Files

| File | What it is |
|---|---|
| `main.py` | App entry point — all screens, navigation, dialogs |
| `data.py` | Canonical 20-paper sample data, synthesis, gaps, and the JSON store |
| `requirements.txt` | `flet==1.1.4` |
| `data.json` | Created on first run — your live data (papers, chapters, meetings, deadlines) |
| `papers.csv` | Created when you use Export CSV |

## Screens

- **Dashboard** — total papers, papers by status and by theme (bar charts),
  thesis word-count progress (29,500 target / 10,200 actual / 19,300
  remaining / 34.6%), and days to the next deadline.
- **Tracker** — all papers with author, year, title, journal, theme, method,
  key finding, relevance and status. Add, edit, delete, search by title or
  author, filter by status and theme. Export the list as CSV.
- **Synthesis** — papers grouped by theme, with What Agrees / What Conflicts /
  Key Gap / Implication per theme.
- **Gaps** — the six research gaps: external validation in low-resource
  settings; fairness auditing in deployment; clinician-in-the-loop workflows;
  longitudinal outcomes after deployment; explainability for high-stakes
  diagnosis; data quality / EHR missingness handling.
- **Chapters** — editable actual word counts per chapter
  (Introduction 3,000/2,100; Literature Review 8,000/5,400; Methodology
  5,000/1,800; Results 6,000/900; Discussion 5,000/0; Conclusion 2,500/0).
- **Supervisor** — meeting log (4 sample meetings) and deadlines with a
  days-left countdown. Add your own meetings and deadlines.
- **Start Here** — the dashboard in 5 minutes, plus Load sample data /
  Clear sample data and CSV export.

## Data & persistence

All data is saved to `data.json` next to `main.py` on every change, so it
survives restarts. Delete `data.json` (or use **Clear sample data** then
**Load sample data** in Start Here) to start over from the canonical
20-paper sample set. Nothing is uploaded anywhere — the app is fully local.

## Layout

The layout is scrollable with no fixed wide tables, so it adapts to phone
screens as well as desktop windows.
