# PhD Research Dashboard

A React 18 and TypeScript workspace for a literature review and thesis. The
interface uses the name Research Desk.

## Start the app

Use Node.js 20.19+ or a current LTS release.

```sh
npm ci
npm run dev
```

Open the local URL printed by Vite. Run `npm run build` to type-check and build
`dist/`. After building, `npm run preview` serves the production build locally.

## Workflow

1. **Dashboard** shows current reading status, coverage by theme, total words
   written and the next incomplete deadline. Overdue deadlines are shown separately.
2. **Literature Tracker** adds, edits and deletes papers. Search covers all
   fields. The status and theme filters combine with search. Choose an existing
   theme or type a new one. Export results downloads the current filtered view.
3. **Synthesis Matrix** updates from the tracker and groups papers by theme so
   methods, findings and relevance can be compared together.
4. **Gap Analysis** records evidence or limitations, research opportunities and
   how far you have progressed in investigating each gap.
5. **Chapter Tracker** updates thesis progress from editable chapter targets and
   word counts.
6. **Supervisor Log** records meeting notes and follow-up actions.
7. **Deadlines** lets you create milestones and mark them complete.

The global **Export CSV** menu exports all records for the selected area.
Exports use UTF-8 with a BOM for spreadsheet compatibility. The Literature
Tracker CSV opens in Excel and the web tracker has no fixed 300-paper limit.

Changes are saved in this browser profile's localStorage for the current site
address. Use the same browser profile and URL to reopen your data. CSV exports
can be kept separately.

Choose a display language in the top bar. The browser remembers your selection.
The menu provides English, French, Spanish, Dutch, German, Italian, Portuguese,
Arabic, Simplified Chinese, Hindi and Urdu. Research records and CSV data keep
their original values.

## Sample workspace

The 20 machine-learning-in-healthcare records are fictional examples. Statuses
are To Read (4), Reading (5), Read (7) and Cited (4). Themes are Diagnosis (4),
Imaging (5), Clinical Prediction (4), Ethics & Bias (3) and Deployment (4).
The four sample deadlines are March 15, May 1, September 30 and December 15, 2027.
Existing browser workspaces upgrade recognizable sample records in place and
preserve custom deadlines, completion flags and other records. The initial thesis
totals are 29,500 target words, 10,200 words written, 19,300 remaining and 34.6%
complete.

## Source

| File | Responsibility |
| --- | --- |
| `src/main.tsx` | React entry point |
| `src/App.tsx` | Navigation, localStorage persistence, filters and workspace sections |
| `src/Dashboard.tsx` | Charts, progress and deadline summary |
| `src/Editor.tsx` | Shared accessible record editor |
| `src/model.ts` | Data types, word totals, dates and CSV serialization |
| `src/sample.ts` | Fictional sample records and initial chapter counts |
| `src/styles.css` | Responsive layout and visual styles |
