# PhD Research Dashboard — Web App

Literature-review + thesis dashboard for a PhD on machine learning in healthcare.
React + TypeScript + Vite. All data is stored locally in the browser
(`localStorage`); there is no server, no account, and nothing is uploaded.

## What it includes

- **Dashboard** — 20 papers by status (To Read 4, Reading 5, Read 7, Cited 4)
  and by theme (Diagnosis 4, Imaging 5, Clinical Prediction 4, Ethics & Bias 3,
  Deployment 4, Other 0); word-count progress 29,500 target / 10,200 actual /
  19,300 remaining (34.6%); days to the next deadline; CSS bar charts.
- **Literature Tracker** — the 20-paper sample set (author, year, title,
  journal, theme, method, key finding, relevance, status). Add, edit, delete,
  search by title/author, filter by status and theme. CSV export.
- **Synthesis Matrix** — per-theme What Agrees / What Conflicts / Key Gap /
  Implication, derived from the sample papers.
- **Gap Analysis** — 6 gaps: external validation in low-resource settings;
  fairness auditing in deployment; clinician-in-the-loop workflows;
  longitudinal outcomes after deployment; explainability for high-stakes
  diagnosis; data quality / EHR missingness handling.
- **Chapter Tracker** — Introduction 3000/2100, Literature Review 8000/5400,
  Methodology 5000/1800, Results 6000/900, Discussion 5000/0, Conclusion
  2500/0; totals 29,500 / 10,200 / 19,300 (34.6%). Actual word counts are
  editable in place.
- **Supervisor Log + Deadlines** — 4 sample meetings (2026-01-20, 2026-02-10,
  2026-02-28, 2026-03-10) and 4 deadlines (2026-03-15 literature review draft,
  2026-05-01 methodology draft, 2026-09-30 full thesis draft, 2026-12-15 final
  submission) with days-left countdowns computed from today.
- **Start Here** — how to use the dashboard in 5 minutes.
- **Load sample data / Clear sample data** buttons in the header.

## How to run

Requires Node.js 18+ and npm.

```bash
cd web
npm install
npm run dev
```

Open the URL Vite prints (usually http://localhost:5173).

## Production build

```bash
npm run build
npm run preview
```

`npm run build` type-checks (`tsc -b`) and bundles to `dist/`.
Serve `dist/` with any static host.

## Data & privacy

- Sample data is the canonical 20-paper set on ML in healthcare (2016–2021).
- Edits are saved automatically to `localStorage` key
  `phd-research-dashboard-v1` and survive reload.
- **Export papers (CSV)** downloads `phd-literature-tracker.csv`.
- **Clear sample data** empties papers, chapters, meetings and deadlines;
  **Load sample data** restores the sample set.
