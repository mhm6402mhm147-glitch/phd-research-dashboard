# PhD Research Dashboard

A complete software version of the PhD / Research Literature-Review + Thesis Dashboard — built locally, not published anywhere and not pushed to GitHub (the GitHub repo is still blocked pending the Muse GitHub App installation).

It helps PhD and masters students keep track of the papers they read, synthesise them by theme, spot gaps in the literature, track thesis chapters by word count, log supervisor meetings, and hit deadlines.

## What is in this project

| Part | Location | What it is |
|---|---|---|
| Web app | `web/` | React + TypeScript (Vite). Runs in the browser on desktop and mobile. Saves data to localStorage. |
| Desktop / mobile app | `flet/` | Python + Flet. Same screens and features. Saves data to a local `data.json` file. |
| Excel workbook | `~/workspace/your_files/phd-research-dashboard-excel/phd-research-dashboard.xlsx` | The original 7-sheet Excel workbook (Start Here, Dashboard, Literature Tracker with 300 rows, Synthesis Matrix, Gap Analysis, Chapter Tracker, Supervisor Log + Deadlines). Sold with the apps as one ZIP on Etsy. |

All three share the same sample data, so the numbers match everywhere.

## Sample data (built in, replaceable)

- **20 sample papers** on machine learning in healthcare.
- By status: To Read 4, Reading 5, Read 7, Cited 4.
- By theme: Diagnosis 4, Imaging 5, Clinical Prediction 4, Ethics & Bias 3, Deployment 4, Other 0.
- **Chapters:** Introduction 3,000 / 2,100 words, Literature Review 8,000 / 5,400, Methodology 5,000 / 1,800, Results 6,000 / 900, Discussion 5,000 / 0, Conclusion 2,500 / 0.
- **Totals:** 29,500 target / 10,200 actual / 19,300 remaining / 34.6%.
- **Deadlines:** 2026-03-15 Literature review draft, 2026-05-01 Methodology draft, 2026-09-30 Full thesis draft, 2026-12-15 Final submission.
- **Supervisor log:** 4 sample meetings. **Gap analysis:** 6 gaps.

Use **Load sample data** / **Clear sample data** in either app to reset or start blank. The sample papers are sample data — buyers replace them with their own.

## Features (in both apps)

- **Dashboard** — papers by status and theme (bar charts), word-count progress, days to next deadline.
- **Literature Tracker** — add, edit, delete, search (title/author), and filter papers by status and theme. Fields: author, year, title, journal, theme, method, key finding, relevance, status.
- **Synthesis Matrix** — papers grouped by theme, with What Agrees / What Conflicts / Key Gap / Implication per theme.
- **Gap Analysis** — the 6 gaps listed above, with linked themes.
- **Chapter Tracker** — target vs actual words per chapter, % complete, editable actual word counts.
- **Supervisor Log + Deadlines** — meeting notes and feedback, deadline countdown.
- **Start Here** — how to use it in 5 minutes.
- **Export** — CSV export of the paper list in both apps.

## How to run

### Web app

```bash
cd web
npm install
npm run dev      # usually http://localhost:5173
# production build:
npm run build && npm run preview
```

### Flet app

```bash
cd flet
pip install -r requirements.txt   # flet==1.1.4
flet run main.py
# or: python main.py
```

## Verification

- Web: `npm install` (67 packages, no errors) and `npm run build` passed — built in 1.26s, exit 0. Preview served HTTP 200. Counts and chapter totals were checked by script against `web/src/data.ts` and match the numbers above.
- Flet: `python -m py_compile main.py data.py` passed; `import main` passed with flet 1.1.4 in a throwaway venv. Data assertions passed (20 papers, status/theme counts, word totals, 4 meetings, 4 deadlines, 6 gaps). Persistence round-trip (edit → reload → reset → clear → reload) and CSV export (20 rows) passed. Headless stub-page smoke test built all 7 sections, and search/filter/add/delete/dialogs worked.
- Flet fixes made during verification: buttons use `content` (not `text=`), `ft.run(main)` (not `ft.app`), `ft.Padding(...)` (not `ft.padding.only/symmetric`), and a tracker-list update guarded until the page is attached. Code is pinned to flet 1.1.4.

## Limits / things to know

- The Flet GUI was **not** launched visually — this VM has no display, so verification was compile + import + headless rendering, not a live visual run. Run it on a machine with a display (or `flet run --web`) to eyeball it.
- Three of the four sample deadlines (2026-03-15, 2026-05-01, 2026-09-30) are already past as of 28 Nov 2026; the apps show them as overdue in red, and the next deadline is Final submission, 2026-12-15. The dates were kept as specified — update them if you want all deadlines in the future.
- The HTML reading-log app from the earlier Excel+HTML build is separate from these two apps; the web app here replaces it as the full software version.
- Nothing here has been pushed to GitHub or published. When the GitHub App installation is done, the repo `phd-research-dashboard` can be created and this folder pushed.
