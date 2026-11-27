"""PhD Research Dashboard — Flet app.

Screens: Dashboard, Literature Tracker, Synthesis Matrix, Gap Analysis,
Chapter Tracker, Supervisor Log + Deadlines, Start Here.
Data lives in data.json next to this file (created on first run from the
canonical sample data in data.py) and survives restarts.

Run:
    pip install -r requirements.txt
    flet run main.py        # or: python main.py
"""

from __future__ import annotations

import datetime
import os

import flet as ft

from data import (
    CSV_FILE,
    GAPS,
    STATUSES,
    SYNTHESIS,
    THEMES,
    Store,
    status_counts,
    theme_counts,
    word_totals,
)

SECTIONS = [
    "Dashboard",
    "Tracker",
    "Synthesis",
    "Gaps",
    "Chapters",
    "Supervisor",
    "Start Here",
]

STATUS_COLORS = {
    "To Read": ft.Colors.GREY_600,
    "Reading": ft.Colors.AMBER_700,
    "Read": ft.Colors.BLUE_700,
    "Cited": ft.Colors.GREEN_700,
}
THEME_COLORS = {
    "Diagnosis": ft.Colors.TEAL_700,
    "Imaging": ft.Colors.INDIGO_700,
    "Clinical Prediction": ft.Colors.DEEP_PURPLE_700,
    "Ethics & Bias": ft.Colors.ORANGE_800,
    "Deployment": ft.Colors.BROWN_700,
    "Other": ft.Colors.GREY_600,
}


def _days_left(date_str: str) -> int | None:
    try:
        target = datetime.date.fromisoformat(date_str)
    except ValueError:
        return None
    return (target - datetime.date.today()).days


def _days_text(date_str: str) -> str:
    days = _days_left(date_str)
    if days is None:
        return date_str
    if days > 1:
        return f"{days} days left"
    if days == 1:
        return "1 day left"
    if days == 0:
        return "Due today"
    return f"Passed {-days} day(s) ago"


class App:
    def __init__(self, page: ft.Page):
        self.page = page
        self.store = Store()
        self.section = "Dashboard"
        self.search = ""
        self.status_filter = "All"
        self.theme_filter = "All"
        self.tracker_list = ft.Column(spacing=10)
        self.chapter_fields: dict[str, ft.TextField] = {}
        self._dialog: ft.AlertDialog | None = None

        page.title = "PhD Research Dashboard"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.padding = 0

    # -- generic helpers --------------------------------------------------
    def snack(self, message: str) -> None:
        bar = ft.SnackBar(content=ft.Text(message), open=True)
        self.page.overlay.append(bar)
        self.page.update()

    def show_dialog(self, dialog: ft.AlertDialog) -> None:
        self._dialog = dialog
        self.page.show_dialog(dialog)

    def close_dialog(self) -> None:
        if self._dialog is not None:
            self._dialog.open = False
            self.page.update()
            self._dialog = None

    def card(self, *controls, padding: int = 14) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                content=ft.Column(controls, spacing=6, tight=True),
                padding=padding,
            )
        )

    def heading(self, text: str, size: int = 20) -> ft.Text:
        return ft.Text(text, size=size, weight=ft.FontWeight.BOLD)

    def bar_row(self, label: str, count: int, maximum: int, color) -> ft.Control:
        pct = (count / maximum) if maximum else 0
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(label, size=13, expand=True),
                        ft.Text(str(count), size=13, weight=ft.FontWeight.BOLD),
                    ],
                    spacing=8,
                ),
                ft.Container(
                    content=ft.Container(
                        bgcolor=color,
                        height=10,
                        width=max(6, int(pct * 220)),
                        border_radius=5,
                    ),
                    bgcolor=ft.Colors.GREY_200,
                    height=10,
                    border_radius=5,
                ),
            ],
            spacing=3,
            tight=True,
        )

    # -- navigation / rebuild ---------------------------------------------
    def rebuild(self) -> None:
        page = self.page
        nav = ft.Row(
            [
                (
                    ft.FilledButton(
                        name,
                        on_click=lambda e, n=name: self.go(n),
                    )
                    if name == self.section
                    else ft.OutlinedButton(
                        name,
                        on_click=lambda e, n=name: self.go(n),
                    )
                )
                for name in SECTIONS
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=6,
        )
        content = self.build_section()
        page.controls = [
            ft.AppBar(
                title=ft.Text("PhD Research Dashboard"),
                bgcolor=ft.Colors.INDIGO_700,
                color=ft.Colors.WHITE,
            ),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Container(content=nav, padding=ft.Padding(12, 10, 12, 4)),
                        ft.Container(
                            content=ft.Column([content], scroll=ft.ScrollMode.AUTO, expand=True),
                            padding=ft.Padding(12, 4, 12, 12),
                            expand=True,
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
                expand=True,
            ),
        ]
        page.update()

    def go(self, section: str) -> None:
        self.section = section
        self.rebuild()

    def build_section(self) -> ft.Control:
        builders = {
            "Dashboard": self.build_dashboard,
            "Tracker": self.build_tracker,
            "Synthesis": self.build_synthesis,
            "Gaps": self.build_gaps,
            "Chapters": self.build_chapters,
            "Supervisor": self.build_supervisor,
            "Start Here": self.build_start_here,
        }
        return builders[self.section]()

    # -- Dashboard ----------------------------------------------------------
    def build_dashboard(self) -> ft.Control:
        data = self.store.data
        papers = data["papers"]
        sc = status_counts(papers)
        tc = theme_counts(papers)
        totals = word_totals(data["chapters"])

        upcoming = sorted(
            data["deadlines"],
            key=lambda d: (_days_left(d["date"]) is not None and _days_left(d["date"]) < 0,
                           d["date"]),
        )
        next_deadline = upcoming[0] if upcoming else None

        stat_cards = [
            self.card(
                ft.Text("Total papers", size=13, color=ft.Colors.GREY_700),
                ft.Text(str(len(papers)), size=28, weight=ft.FontWeight.BOLD),
            ),
            self.card(
                ft.Text("Words written", size=13, color=ft.Colors.GREY_700),
                ft.Text(f"{totals['actual']:,}", size=28, weight=ft.FontWeight.BOLD),
                ft.Text(f"of {totals['target']:,} target", size=13),
            ),
            self.card(
                ft.Text("Words remaining", size=13, color=ft.Colors.GREY_700),
                ft.Text(f"{totals['remaining']:,}", size=28, weight=ft.FontWeight.BOLD),
                ft.Text(f"{totals['pct']}% complete", size=13),
            ),
        ]
        deadline_card = self.card(
            ft.Text("Next deadline", size=13, color=ft.Colors.GREY_700),
            ft.Text(next_deadline["title"], size=16, weight=ft.FontWeight.BOLD)
            if next_deadline else ft.Text("No deadlines set", size=16),
            ft.Text(
                f"{next_deadline['date']} — {_days_text(next_deadline['date'])}"
                if next_deadline else "",
                size=13,
            ),
        )
        progress_card = self.card(
            ft.Text("Thesis word-count progress", size=14, weight=ft.FontWeight.BOLD),
            ft.ProgressBar(value=totals["pct"] / 100.0, height=12,
                           color=ft.Colors.INDIGO_700, bgcolor=ft.Colors.GREY_200),
            ft.Text(
                f"{totals['actual']:,} / {totals['target']:,} words "
                f"({totals['pct']}%) — {totals['remaining']:,} to go",
                size=13,
            ),
        )
        status_card = self.card(
            ft.Text("Papers by status", size=14, weight=ft.FontWeight.BOLD),
            *[
                self.bar_row(s, sc[s], max(1, len(papers)), STATUS_COLORS[s])
                for s in STATUSES
            ],
        )
        theme_card = self.card(
            ft.Text("Papers by theme", size=14, weight=ft.FontWeight.BOLD),
            *[
                self.bar_row(t, tc[t], max(1, len(papers)), THEME_COLORS[t])
                for t in THEMES
            ],
        )
        return ft.Column(
            [
                self.heading("Dashboard"),
                ft.Row(stat_cards, wrap=True, spacing=10),
                deadline_card,
                progress_card,
                status_card,
                theme_card,
                ft.Text(
                    "Tip: use the Tracker to change a paper's status — "
                    "these charts update automatically.",
                    size=12, color=ft.Colors.GREY_700,
                ),
            ],
            spacing=12,
        )

    # -- Literature Tracker -------------------------------------------------
    def filtered_papers(self) -> list:
        query = self.search.strip().lower()
        out = []
        for p in self.store.data["papers"]:
            if self.status_filter != "All" and p["status"] != self.status_filter:
                continue
            if self.theme_filter != "All" and p["theme"] != self.theme_filter:
                continue
            if query and query not in p["title"].lower() and query not in p["authors"].lower():
                continue
            out.append(p)
        return out

    def refresh_tracker_list(self) -> None:
        papers = self.filtered_papers()
        controls: list[ft.Control] = []
        if not papers:
            controls.append(ft.Text("No papers match the current search / filters."))
        for p in papers:
            controls.append(
                self.card(
                    ft.Text(p["title"], size=15, weight=ft.FontWeight.BOLD),
                    ft.Text(f"{p['authors']} ({p['year']}) — {p['journal']}", size=13),
                    ft.Text(f"Theme: {p['theme']}  •  Method: {p['method']}", size=13),
                    ft.Text(f"Key finding: {p['finding']}", size=13),
                    ft.Row(
                        [
                            ft.Text(f"Relevance: {p['relevance']}", size=13),
                            ft.Container(
                                content=ft.Text(p["status"], size=12, color=ft.Colors.WHITE),
                                bgcolor=STATUS_COLORS.get(p["status"], ft.Colors.GREY_600),
                                padding=ft.Padding(2, 8, 2, 8),
                                border_radius=10,
                            ),
                        ],
                        spacing=10,
                    ),
                    ft.Row(
                        [
                            ft.TextButton(
                                "Edit",
                                icon=ft.Icons.EDIT,
                                on_click=lambda e, pid=p["id"]: self.open_paper_dialog(pid),
                            ),
                            ft.TextButton(
                                "Delete",
                                icon=ft.Icons.DELETE,
                                on_click=lambda e, pid=p["id"]: self.confirm_delete(pid),
                            ),
                        ],
                        spacing=4,
                    ),
                )
            )
        self.tracker_list.controls = controls
        # During the first build the list is not attached to the page yet;
        # page.update() in rebuild() renders it then.
        try:
            self.tracker_list.update()
        except RuntimeError:
            pass

    def build_tracker(self) -> ft.Control:
        search = ft.TextField(
            label="Search title or author",
            value=self.search,
            prefix_icon=ft.Icons.SEARCH,
            on_change=lambda e: (setattr(self, "search", e.control.value),
                                 self.refresh_tracker_list()),
        )
        status_dd = ft.Dropdown(
            label="Status",
            value=self.status_filter,
            options=[ft.DropdownOption(key="All", text="All statuses")]
                    + [ft.DropdownOption(key=s, text=s) for s in STATUSES],
            on_select=lambda e: (setattr(self, "status_filter", e.control.value),
                                 self.refresh_tracker_list()),
            expand=True,
        )
        theme_dd = ft.Dropdown(
            label="Theme",
            value=self.theme_filter,
            options=[ft.DropdownOption(key="All", text="All themes")]
                    + [ft.DropdownOption(key=t, text=t) for t in THEMES],
            on_select=lambda e: (setattr(self, "theme_filter", e.control.value),
                                 self.refresh_tracker_list()),
            expand=True,
        )
        self.refresh_tracker_list()
        return ft.Column(
            [
                self.heading("Literature Tracker"),
                ft.Row(
                    [
                        ft.FilledButton("Add paper", icon=ft.Icons.ADD,
                                        on_click=lambda e: self.open_paper_dialog(None)),
                        ft.OutlinedButton("Export CSV", icon=ft.Icons.DOWNLOAD,
                                          on_click=self.export_csv),
                    ],
                    spacing=8, wrap=True,
                ),
                search,
                ft.Row([status_dd, theme_dd], spacing=10),
                ft.Text(f"{len(self.store.data['papers'])} papers in the library",
                        size=12, color=ft.Colors.GREY_700),
                self.tracker_list,
            ],
            spacing=12,
        )

    def export_csv(self, e) -> None:
        path = self.store.export_papers_csv()
        self.snack(f"Exported {len(self.store.data['papers'])} papers to {path}")

    def open_paper_dialog(self, paper_id: int | None) -> None:
        paper = next((p for p in self.store.data["papers"] if p["id"] == paper_id), None) \
            if paper_id is not None else None
        get = lambda k, default="": (paper.get(k, default) if paper else default)
        fields = {
            "authors": ft.TextField(label="Authors", value=str(get("authors"))),
            "year": ft.TextField(label="Year", value=str(get("year", "")),
                                 keyboard_type=ft.KeyboardType.NUMBER),
            "title": ft.TextField(label="Title", value=str(get("title")), multiline=True),
            "journal": ft.TextField(label="Journal", value=str(get("journal"))),
            "theme": ft.Dropdown(
                label="Theme", value=str(get("theme", "Other")),
                options=[ft.DropdownOption(key=t, text=t) for t in THEMES]),
            "method": ft.TextField(label="Method", value=str(get("method"))),
            "finding": ft.TextField(label="Key finding", value=str(get("finding")),
                                    multiline=True),
            "relevance": ft.Dropdown(
                label="Relevance", value=str(get("relevance", "Medium")),
                options=[ft.DropdownOption(key=r, text=r)
                         for r in ("High", "Medium", "Low")]),
            "status": ft.Dropdown(
                label="Status", value=str(get("status", "To Read")),
                options=[ft.DropdownOption(key=s, text=s) for s in STATUSES]),
        }

        def save(_e):
            try:
                year = int(fields["year"].value or 0)
            except ValueError:
                self.snack("Year must be a number.")
                return
            if not fields["title"].value.strip() or not fields["authors"].value.strip():
                self.snack("Title and authors are required.")
                return
            record = {
                "id": paper["id"] if paper else None,
                "authors": fields["authors"].value.strip(),
                "year": year,
                "title": fields["title"].value.strip(),
                "journal": fields["journal"].value.strip(),
                "theme": fields["theme"].value or "Other",
                "method": fields["method"].value.strip(),
                "finding": fields["finding"].value.strip(),
                "relevance": fields["relevance"].value or "Medium",
                "status": fields["status"].value or "To Read",
            }
            self.store.upsert_paper(record)
            self.close_dialog()
            self.snack("Paper saved.")
            self.rebuild()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Edit paper" if paper else "Add paper"),
            content=ft.Column(list(fields.values()), spacing=10, scroll=ft.ScrollMode.AUTO,
                              height=420),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.close_dialog()),
                ft.FilledButton("Save", on_click=save),
            ],
        )
        self.show_dialog(dialog)

    def confirm_delete(self, paper_id: int) -> None:
        paper = next(p for p in self.store.data["papers"] if p["id"] == paper_id)

        def do_delete(_e):
            self.store.delete_paper(paper_id)
            self.close_dialog()
            self.snack("Paper deleted.")
            self.rebuild()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Delete paper?"),
            content=ft.Text(f"Delete “{paper['title']}” by {paper['authors']}?"),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.close_dialog()),
                ft.FilledButton("Delete", on_click=do_delete),
            ],
        )
        self.show_dialog(dialog)

    # -- Synthesis Matrix -----------------------------------------------------
    def build_synthesis(self) -> ft.Control:
        papers = self.store.data["papers"]
        cards: list[ft.Control] = [self.heading("Synthesis Matrix")]
        for theme in THEMES:
            if theme == "Other" and theme_counts(papers)["Other"] == 0:
                continue
            syn = SYNTHESIS[theme]
            theme_papers = [p for p in papers if p["theme"] == theme]
            cards.append(
                self.card(
                    ft.Text(f"{theme} ({len(theme_papers)} papers)", size=16,
                            weight=ft.FontWeight.BOLD),
                    ft.Text(
                        "Papers: " + "; ".join(
                            f"{p['authors']} ({p['year']})" for p in theme_papers
                        ) if theme_papers else "No papers in this theme yet.",
                        size=13,
                    ),
                    ft.Text(f"What agrees: {syn['agrees']}", size=13),
                    ft.Text(f"What conflicts: {syn['conflicts']}", size=13),
                    ft.Text(f"Key gap: {syn['gap']}", size=13),
                    ft.Text(f"Implication: {syn['implication']}", size=13),
                )
            )
        return ft.Column(cards, spacing=12)

    # -- Gap Analysis ---------------------------------------------------------
    def build_gaps(self) -> ft.Control:
        cards: list[ft.Control] = [
            self.heading("Gap Analysis"),
            ft.Text(
                "Six gaps the literature leaves open — each one is a possible "
                "contribution for the thesis.",
                size=13, color=ft.Colors.GREY_700,
            ),
        ]
        for i, gap in enumerate(GAPS, start=1):
            cards.append(
                self.card(
                    ft.Text(f"{i}. {gap['title']}", size=15, weight=ft.FontWeight.BOLD),
                    ft.Text(gap["detail"], size=13),
                    ft.Text(f"Related themes: {gap['related']}", size=12,
                            color=ft.Colors.GREY_700),
                )
            )
        return ft.Column(cards, spacing=12)

    # -- Chapter Tracker ------------------------------------------------------
    def build_chapters(self) -> ft.Control:
        totals = word_totals(self.store.data["chapters"])
        self.chapter_fields = {}
        rows: list[ft.Control] = [
            self.heading("Chapter Tracker"),
            self.card(
                ft.Text("Overall progress", size=14, weight=ft.FontWeight.BOLD),
                ft.ProgressBar(value=totals["pct"] / 100.0, height=12,
                               color=ft.Colors.INDIGO_700, bgcolor=ft.Colors.GREY_200),
                ft.Text(
                    f"{totals['actual']:,} / {totals['target']:,} words "
                    f"({totals['pct']}%) — {totals['remaining']:,} remaining",
                    size=13,
                ),
            ),
        ]
        for chapter in self.store.data["chapters"]:
            pct = (chapter["actual"] / chapter["target"] * 100) if chapter["target"] else 0
            field = ft.TextField(
                label="Words written",
                value=str(chapter["actual"]),
                keyboard_type=ft.KeyboardType.NUMBER,
                width=140,
            )
            self.chapter_fields[chapter["name"]] = field
            rows.append(
                self.card(
                    ft.Text(chapter["name"], size=15, weight=ft.FontWeight.BOLD),
                    ft.ProgressBar(value=min(1.0, chapter["actual"] / chapter["target"])
                                   if chapter["target"] else 0,
                                   height=10, color=ft.Colors.TEAL_700,
                                   bgcolor=ft.Colors.GREY_200),
                    ft.Row(
                        [
                            ft.Text(
                                f"{chapter['actual']:,} / {chapter['target']:,} words "
                                f"({pct:.1f}%)",
                                size=13, expand=True,
                            ),
                            field,
                        ],
                        spacing=10,
                    ),
                )
            )

        def save_counts(_e):
            for chapter in self.store.data["chapters"]:
                raw = self.chapter_fields[chapter["name"]].value or "0"
                try:
                    value = max(0, int(raw))
                except ValueError:
                    self.snack(f"“{raw}” is not a number — check {chapter['name']}.")
                    return
                chapter["actual"] = value
            self.store.save()
            self.snack("Word counts saved.")
            self.rebuild()

        rows.append(
            ft.FilledButton("Save word counts", icon=ft.Icons.SAVE, on_click=save_counts)
        )
        rows.append(
            ft.Text(
                f"Totals: {totals['target']:,} target / {totals['actual']:,} actual / "
                f"{totals['remaining']:,} remaining ({totals['pct']}%)",
                size=13, weight=ft.FontWeight.BOLD,
            )
        )
        return ft.Column(rows, spacing=12)

    # -- Supervisor Log + Deadlines -------------------------------------------
    def build_supervisor(self) -> ft.Control:
        meetings = sorted(self.store.data["meetings"], key=lambda m: m["date"])
        deadlines = sorted(self.store.data["deadlines"], key=lambda d: d["date"])
        meeting_cards = [
            self.card(
                ft.Text(f"{m['date']} — {m['title']}", size=15, weight=ft.FontWeight.BOLD),
                ft.Text(m["notes"], size=13),
            )
            for m in meetings
        ]
        deadline_cards = [
            self.card(
                ft.Text(d["title"], size=15, weight=ft.FontWeight.BOLD),
                ft.Text(f"{d['date']} — {_days_text(d['date'])}", size=13),
            )
            for d in deadlines
        ]
        return ft.Column(
            [
                self.heading("Supervisor Log"),
                ft.Row(
                    [
                        ft.FilledButton("Add meeting", icon=ft.Icons.ADD,
                                        on_click=lambda e: self.open_meeting_dialog()),
                        ft.OutlinedButton("Add deadline", icon=ft.Icons.ADD,
                                          on_click=lambda e: self.open_deadline_dialog()),
                    ],
                    spacing=8, wrap=True,
                ),
                *meeting_cards,
                self.heading("Deadlines", size=18),
                *deadline_cards,
            ],
            spacing=12,
        )

    def open_meeting_dialog(self) -> None:
        date_f = ft.TextField(label="Date (YYYY-MM-DD)", value=datetime.date.today().isoformat())
        title_f = ft.TextField(label="Title")
        notes_f = ft.TextField(label="Notes", multiline=True)

        def save(_e):
            if not title_f.value.strip():
                self.snack("Title is required.")
                return
            try:
                datetime.date.fromisoformat(date_f.value.strip())
            except ValueError:
                self.snack("Date must be YYYY-MM-DD.")
                return
            self.store.data["meetings"].append({
                "date": date_f.value.strip(),
                "title": title_f.value.strip(),
                "notes": notes_f.value.strip(),
            })
            self.store.save()
            self.close_dialog()
            self.snack("Meeting added.")
            self.rebuild()

        self.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Add meeting"),
            content=ft.Column([date_f, title_f, notes_f], spacing=10, tight=True),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.close_dialog()),
                ft.FilledButton("Save", on_click=save),
            ],
        ))

    def open_deadline_dialog(self) -> None:
        date_f = ft.TextField(label="Date (YYYY-MM-DD)")
        title_f = ft.TextField(label="Deadline")

        def save(_e):
            if not title_f.value.strip():
                self.snack("Title is required.")
                return
            try:
                datetime.date.fromisoformat(date_f.value.strip())
            except ValueError:
                self.snack("Date must be YYYY-MM-DD.")
                return
            self.store.data["deadlines"].append({
                "date": date_f.value.strip(),
                "title": title_f.value.strip(),
            })
            self.store.save()
            self.close_dialog()
            self.snack("Deadline added.")
            self.rebuild()

        self.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Add deadline"),
            content=ft.Column([date_f, title_f], spacing=10, tight=True),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.close_dialog()),
                ft.FilledButton("Save", on_click=save),
            ],
        ))

    # -- Start Here -----------------------------------------------------------
    def build_start_here(self) -> ft.Control:
        steps = [
            ("1. Look at the Dashboard", "20 papers, word-count progress "
             "(10,200 / 29,500 words, 34.6%) and your next deadline at a glance."),
            ("2. Work the Tracker", "Search by title or author, filter by status "
             "or theme, and move papers from To Read → Reading → Read → Cited."),
            ("3. Read the Synthesis Matrix", "Each theme summarises what the "
             "papers agree on, where they conflict, the key gap and what it "
             "means for your thesis."),
            ("4. Pick a gap", "The Gap Analysis lists six open gaps — each one "
             "is a possible thesis contribution."),
            ("5. Track your writing", "Update actual word counts in the Chapter "
             "Tracker and log supervisor meetings and deadlines."),
        ]
        cards = [self.heading("Start Here — your dashboard in 5 minutes")]
        for title, body in steps:
            cards.append(self.card(ft.Text(title, size=15, weight=ft.FontWeight.BOLD),
                                   ft.Text(body, size=13)))
        cards.append(
            self.card(
                ft.Text("Your data", size=15, weight=ft.FontWeight.BOLD),
                ft.Text(
                    "Everything is saved to data.json next to this app and "
                    "survives restarts. Export the paper list any time as CSV.",
                    size=13,
                ),
                ft.Row(
                    [
                        ft.OutlinedButton("Export papers as CSV",
                                          icon=ft.Icons.DOWNLOAD,
                                          on_click=self.export_csv),
                        ft.OutlinedButton("Load sample data",
                                          icon=ft.Icons.REFRESH,
                                          on_click=self.load_sample),
                        ft.TextButton("Clear sample data",
                                      icon=ft.Icons.DELETE,
                                      on_click=self.confirm_clear),
                    ],
                    spacing=8, wrap=True,
                ),
                ft.Text(f"Data file: {self.store.path}", size=12,
                        color=ft.Colors.GREY_700),
                ft.Text(f"CSV export: {CSV_FILE}", size=12,
                        color=ft.Colors.GREY_700),
            )
        )
        return ft.Column(cards, spacing=12)

    def load_sample(self, e) -> None:
        self.store.reset_to_sample()
        self.snack("Sample data loaded (20 papers).")
        self.rebuild()

    def confirm_clear(self, e) -> None:
        def do_clear(_e):
            self.store.clear_all()
            self.close_dialog()
            self.snack("All data cleared. Use “Load sample data” to restore it.")
            self.rebuild()

        self.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Clear all data?"),
            content=ft.Text(
                "This deletes all papers, chapters, meetings and deadlines. "
                "You can restore the sample data afterwards."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.close_dialog()),
                ft.FilledButton("Clear everything", on_click=do_clear),
            ],
        ))


def main(page: ft.Page) -> None:
    App(page).rebuild()


if __name__ == "__main__":
    ft.run(main)
