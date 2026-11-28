# PhD Research Dashboard · Python/Flet

Research Desk is a desktop workspace for PhD and master's students. It tracks
literature, thesis chapters, supervision and deadlines.

## Run on Windows

1. Extract the ZIP and open PowerShell in the extracted project directory.
2. Use a supported 64-bit Python installation. Python 3.12 or newer is recommended.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Run on macOS or Linux

Open a terminal in the extracted project directory.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

On the first launch, Flet may download its platform-specific desktop runtime.
Linux needs a graphical desktop session. See the
[Flet installation guide](https://flet.dev/docs/getting-started/installation/)
for supported platforms and desktop prerequisites.

## Seven sections

| Section | What you can do |
| --- | --- |
| Dashboard | See paper counts by status and theme, total word progress, and days to the next incomplete deadline. Overdue deadlines appear separately. |
| Literature Tracker | Add, edit and delete papers. Search all nine fields and combine status and theme filters. Use an existing theme or type a new one. Scroll the table sideways to reach all columns. |
| Synthesis Matrix | Compare methods, findings and relevance in tables grouped by the tracker’s current themes. |
| Gap Analysis | Record gaps, supporting evidence or limitations, research opportunities and investigation status. |
| Chapter Tracker | Add, edit or remove chapters and update actual and target words. |
| Supervisor Log | Record or revise meetings, notes and follow-up actions. |
| Deadlines | Add, edit or remove milestones and mark them complete. |

Dates use `YYYY-MM-DD`. The sample workspace uses the same 20 fictional papers
and six chapters as the React version. The four sample deadlines are March 15, May 1,
September 30 and December 15, 2027. An existing workspace upgrades recognizable
sample deadlines in place and preserves custom deadlines and completion flags.

Choose a display language from the globe menu in the top bar. The app saves
the choice locally. The 11 display languages match the React app. Research
records and CSV data keep their original values.

## Local data and CSV export

The app saves automatically after each completed edit. The React app and Flet
app each have their own local workspace.

| Platform | Default data directory |
| --- | --- |
| Windows | `%LOCALAPPDATA%\PhD Research Dashboard` |
| macOS | `~/Library/Application Support/PhD Research Dashboard` |
| Linux | `$XDG_DATA_HOME/phd-research-dashboard` or `~/.local/share/phd-research-dashboard` |

The data file is `workspace.json`. To use a different folder, add
`--data-dir ./my-research` to the command that runs `main.py`. For a complete
backup, close the app and copy `workspace.json` to a safe location.

Use **Export CSV** for all records in a selected section. In the Literature
Tracker, **Export results** includes all matching records across result pages.
Each export goes into the `exports` subfolder of the data directory. The app
shows the saved path and record count. The CSV uses UTF-8 with a BOM for Excel
compatibility.

## Android

The companion GitHub Actions workflow uses the package settings in
`pyproject.toml`. For a manual build, install `flet-cli==1.1.4` and run
`flet build apk . --yes` from the app directory. On Android, use **Share CSV**
after export to save or share the file with another app.

## Source files

| File | Purpose |
| --- | --- |
| `main.py` | Flet desktop window, navigation, charts, tables and editors |
| `workspace.py` | Validation, persistence, search, calculations and CSV export |
| `sample_data.json` | Original demo records and fixed 2027 sample deadlines |
| `requirements.txt` | Python dependencies |
