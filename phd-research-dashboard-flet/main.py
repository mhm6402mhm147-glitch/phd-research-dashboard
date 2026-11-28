"""Flet desktop interface for the PhD Research Dashboard."""

import argparse
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import flet as ft
from filelock import Timeout

from locale_text import LANGUAGES, translate

from workspace import (
    ACCENT_NAMES, DEFAULT_THEME_ACCENT, DEFAULT_THEME_MODE, FIELDS, STATUSES,
    THEME_MODES, WorkspaceStore, days_until, default_data_dir, field_value,
    filter_papers, paper_counts, themes_in, thesis_totals, upcoming_deadlines,
)


# Accent colours. Each entry carries the accent itself plus the dark sidebar
# colour, the pale tint used for soft surfaces, the icon tile colour and the
# bar colour used for theme charts, so every accent stays readable.
ACCENTS = {
    "Purple": {"accent": "#5C48A5", "nav": "#211C37", "soft": "#F0EAF8", "icon_bg": "#7060BB", "bar": "#7764C0"},
    "Teal": {"accent": "#0F766E", "nav": "#0B2E2B", "soft": "#E6F4F2", "icon_bg": "#149A8C", "bar": "#2A9D8F"},
    "Blue": {"accent": "#2563EB", "nav": "#16233F", "soft": "#E8EEFD", "icon_bg": "#3B82F6", "bar": "#4F7CE8"},
    "Green": {"accent": "#15803D", "nav": "#12291A", "soft": "#E6F4EA", "icon_bg": "#22A355", "bar": "#3FA45B"},
    "Rose": {"accent": "#BE185D", "nav": "#2E1220", "soft": "#FCE8F0", "icon_bg": "#D6336C", "bar": "#D65A8A"},
    "Sunset": {"accent": "#C2410C", "nav": "#2E1A0E", "soft": "#FDEEE3", "icon_bg": "#EA580C", "bar": "#E87A3A"},
}


def _mix(first: str, second: str, amount: float) -> str:
    """Blend two hex colours; amount 0 keeps the first, 1 keeps the second."""
    a = tuple(int(first[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(second[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * amount):02X}" for x, y in zip(a, b))


@dataclass(frozen=True)
class Palette:
    """All colours for one mode + accent combination."""
    dark: bool
    ink: str
    muted: str
    accent: str
    nav: str
    page_bg: str
    border: str
    soft: str
    card: str
    red: str
    heading_bg: str
    nav_active: str
    sidebar_sub: str
    icon_bg: str
    tint_green: str
    tint_amber: str
    bar: str
    status_colors: tuple
    pale_status: tuple


def make_palette(mode: str, accent_name: str, brightness=None) -> Palette:
    """Resolve a saved mode + accent into a palette.

    "system" follows the device brightness when it is known, otherwise light.
    """
    accent_name = accent_name if accent_name in ACCENTS else DEFAULT_THEME_ACCENT
    spec = ACCENTS[accent_name]
    if mode == "system":
        dark = brightness is not None and str(getattr(brightness, "value", brightness)) == "dark"
    else:
        dark = mode == "dark"
    if dark:
        page_bg = "#12101B"
        return Palette(
            dark=True, ink="#F2F0FA", muted="#B9B3CC", accent=spec["accent"],
            nav="#14101F", page_bg=page_bg, border="#322C47",
            soft=_mix(spec["accent"], page_bg, 0.78), card="#1D1929", red="#F08A8D",
            heading_bg="#262038", nav_active=_mix(spec["accent"], "#14101F", 0.55),
            sidebar_sub="#A99FC4", icon_bg=spec["icon_bg"],
            tint_green="#1E3A2B", tint_amber="#3A2F1B", bar=spec["bar"],
            status_colors=("#8C7BD3", "#A99BE8", "#C4B5FD", "#6FCF97"),
            pale_status=("#2A2540", "#332A52", "#3A2F5C", "#1E3A2B"),
        )
    return Palette(
        dark=False, ink="#27243A", muted="#5F5A71", accent=spec["accent"],
        nav=spec["nav"], page_bg="#F8F7FB", border="#E8E5EF", soft=spec["soft"],
        card="#FFFFFF", red="#9B3437", heading_bg="#F6F4FA",
        nav_active=_mix(spec["nav"], spec["accent"], 0.35) if accent_name != "Purple" else "#40345E",
        sidebar_sub="#CCC3E3", icon_bg=spec["icon_bg"],
        tint_green="#E8F4EE", tint_amber="#FAF0DC", bar=spec["bar"],
        status_colors=("#B9BFDF", "#8C7BD3", "#6050AD", "#548572"),
        pale_status=("#EFF0F8", "#EDE7FB", "#E3DCFA", "#E6F2EA"),
    )


DEFAULT_PALETTE = make_palette(DEFAULT_THEME_MODE, DEFAULT_THEME_ACCENT)
# Original look, kept as plain names for the startup error screen.
INK = DEFAULT_PALETTE.ink
MUTED = DEFAULT_PALETTE.muted
PURPLE = DEFAULT_PALETTE.accent
NAV = DEFAULT_PALETTE.nav
PAGE_BG = DEFAULT_PALETTE.page_bg
BORDER = DEFAULT_PALETTE.border
SOFT = DEFAULT_PALETTE.soft
WHITE = DEFAULT_PALETTE.card
RED = DEFAULT_PALETTE.red
STATUS_COLORS = DEFAULT_PALETTE.status_colors
PALE_STATUS = DEFAULT_PALETTE.pale_status
PAGE_SIZE = 25
MOBILE = (ft.PagePlatform.ANDROID, ft.PagePlatform.ANDROID_TV, ft.PagePlatform.IOS)

SECTIONS = {
    "dashboard": ("Dashboard", ft.Icons.SPACE_DASHBOARD_OUTLINED, "Track the progress of your literature review and thesis in one place."),
    "papers": ("Literature Tracker", ft.Icons.MENU_BOOK_OUTLINED, "Organize papers and record what each study contributes."),
    "synthesis": ("Synthesis Matrix", ft.Icons.TABLE_CHART_OUTLINED, "Compare methods, findings and relevance within each research theme."),
    "gaps": ("Gap Analysis", ft.Icons.TRACK_CHANGES, "Record gaps in the literature and potential research opportunities."),
    "chapters": ("Chapter Tracker", ft.Icons.CHECKLIST_OUTLINED, "Set chapter word targets and track how much you have written."),
    "meetings": ("Supervisor Log", ft.Icons.CHAT_BUBBLE_OUTLINE, "Record meeting notes and follow-up actions."),
    "deadlines": ("Deadlines", ft.Icons.CALENDAR_TODAY_OUTLINED, "Plan thesis milestones and mark them complete."),
}
EDITOR_LABELS = {
    "papers": ("Add paper", "Edit paper"),
    "gaps": ("Add gap", "Edit research gap"),
    "chapters": ("Add chapter", "Edit chapter"),
    "meetings": ("Log meeting", "Edit meeting"),
    "deadlines": ("Add deadline", "Edit deadline"),
}
EXPORT_SECTIONS = ("papers", "chapters", "gaps", "deadlines", "meetings")


def title(value, size=17, palette=DEFAULT_PALETTE):
    return ft.Text(value, size=size, weight=ft.FontWeight.W_700, color=palette.ink)


def caption(value, palette=DEFAULT_PALETTE, **kwargs):
    return ft.Text(value, size=13, color=palette.muted, **kwargs)


def button(label, handler, icon=None, primary=False, palette=DEFAULT_PALETTE):
    return ft.Button(
        label, icon=icon, on_click=handler, elevation=0,
        bgcolor=palette.accent if primary else palette.soft,
        color=palette.card if primary else palette.accent,
    )


def card(content, padding=18, palette=DEFAULT_PALETTE, **kwargs):
    return ft.Container(
        content=content, bgcolor=palette.card, padding=padding, border_radius=14,
        border=ft.Border.all(1, palette.border), **kwargs,
    )


def empty(message, palette=DEFAULT_PALETTE):
    return card(caption(message, palette), palette=palette)


def progress(value, label, color=None, palette=DEFAULT_PALETTE):
    return ft.ProgressBar(
        value=min(1, max(0, value)), color=color or palette.accent, bgcolor=palette.soft,
        bar_height=9, border_radius=20, semantics_label=label,
    )


def pill(label, color=None, palette=DEFAULT_PALETTE):
    return ft.Container(
        content=ft.Text(label, size=12, color=palette.ink, weight=ft.FontWeight.W_600),
        bgcolor=color or palette.soft, padding=ft.Padding.symmetric(vertical=4, horizontal=8), border_radius=10,
    )


def cell(value, width=None, palette=DEFAULT_PALETTE):
    if isinstance(value, str):
        value = ft.Text(
            value or "—", size=13, color=palette.ink, max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS, tooltip=value if value else None,
        )
    return ft.DataCell(ft.Container(content=value, width=width))


def data_table(labels, rows, palette=DEFAULT_PALETTE):
    table = ft.DataTable(
        columns=[ft.DataColumn(ft.Text(label, weight=ft.FontWeight.W_600, color=palette.ink)) for label in labels],
        rows=rows,
        heading_row_color=palette.heading_bg,
        data_row_min_height=58,
        data_row_max_height=76,
        column_spacing=16,
        horizontal_margin=14,
        divider_thickness=1,
    )
    return ft.Row([table], scroll=ft.ScrollMode.AUTO)


def short_date(value):
    return date.fromisoformat(value).strftime("%b %d, %Y")


class ResearchDesk:
    def __init__(self, page: ft.Page, store: WorkspaceStore):
        self.page = page
        self.store = store
        self.is_mobile = page.platform in MOBILE
        saved_language = store.data.get("language")
        self.language = saved_language if isinstance(saved_language, str) and saved_language in LANGUAGES else "en"
        self.theme_mode, self.theme_accent = store.theme()
        self.palette = make_palette(self.theme_mode, self.theme_accent, getattr(page, "platform_brightness", None))
        self.apply_theme(update=False)
        self.share_service = ft.Share() if self.is_mobile else None
        if self.share_service is not None:
            self.page.services.append(self.share_service)
        self.section = "dashboard"
        self.query = ""
        self.status = ""
        self.theme = ""
        self.paper_page = 0
        self.single_column = None
        self.navigation = ft.Column(spacing=4)
        self.breadcrumb = self.caption("", max_lines=2, overflow=ft.TextOverflow.ELLIPSIS)
        self.body = ft.Column(expand=True, spacing=15, scroll=ft.ScrollMode.AUTO)
        self.sidebar = ft.Container(
            bgcolor=self.palette.nav, width=226, padding=ft.Padding.symmetric(vertical=23, horizontal=14),
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        content=ft.Icon(ft.Icons.SCHOOL_OUTLINED, color=self.palette.card), bgcolor=self.palette.icon_bg,
                        border_radius=11, padding=9,
                    ),
                    ft.Column([
                        ft.Text("Research Desk", color=self.palette.card, size=17, weight=ft.FontWeight.W_700),
                        ft.Text("PhD workspace", color=self.palette.sidebar_sub, size=12),
                    ], spacing=1),
                ]),
                self.navigation,
                ft.Container(expand=True),
                ft.Text("Local JSON workspace", size=12, color=self.palette.sidebar_sub, tooltip=str(store.path)),
            ], spacing=20),
        )
        self.small_navigation = ft.PopupMenuButton(icon=ft.Icons.MENU)
        self.language_menu = ft.PopupMenuButton(icon=ft.Icons.LANGUAGE, icon_color=self.palette.accent, key="language-menu")
        self.theme_menu = ft.PopupMenuButton(icon=ft.Icons.COLOR_LENS_OUTLINED, icon_color=self.palette.accent, key="theme-menu")
        self.export_menu = ft.PopupMenuButton(key="export-menu")
        self.export_label = ft.Text("", color=self.palette.accent, weight=ft.FontWeight.W_600)
        self.export_menu.content = ft.Row([
            ft.Icon(ft.Icons.DOWNLOAD_OUTLINED, size=18, color=self.palette.accent),
            self.export_label,
            ft.Icon(ft.Icons.EXPAND_MORE, size=16, color=self.palette.accent),
        ], spacing=4, tight=True)
        self.bar = ft.Container(
            padding=ft.Padding.symmetric(vertical=10, horizontal=18), bgcolor=self.palette.card,
            content=ft.Row([
                self.small_navigation, ft.Container(content=self.breadcrumb, expand=True),
                self.theme_menu, self.language_menu, self.export_menu,
            ], spacing=8),
        )
        self.shell = ft.Row([
            self.sidebar,
            ft.Column([
                self.bar,
                ft.Container(content=self.body, expand=True, padding=18),
            ], spacing=0, expand=True),
        ], spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    # Per-instance themed helpers: every screen is built through these, so a
    # theme switch re-renders the whole app in the new palette.
    def title(self, value, size=17):
        return title(value, size, self.palette)

    def caption(self, value, **kwargs):
        return caption(value, self.palette, **kwargs)

    def button(self, label, handler, icon=None, primary=False):
        return button(label, handler, icon, primary, self.palette)

    def card(self, content, padding=18, **kwargs):
        return card(content, padding, self.palette, **kwargs)

    def empty(self, message):
        return empty(message, self.palette)

    def progress(self, value, label, color=None):
        return progress(value, label, color, self.palette)

    def pill(self, label, color=None):
        return pill(label, color, self.palette)

    def cell(self, value, width=None):
        return cell(value, width, self.palette)

    def data_table(self, labels, rows):
        return data_table(labels, rows, self.palette)

    def apply_theme(self, update=True):
        """Re-resolve the palette from the saved mode + accent and apply it."""
        self.palette = make_palette(self.theme_mode, self.theme_accent, getattr(self.page, "platform_brightness", None))
        if self.theme_mode == "system":
            self.page.theme_mode = ft.ThemeMode.SYSTEM
        elif self.palette.dark:
            self.page.theme_mode = ft.ThemeMode.DARK
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
        try:
            self.page.theme = ft.Theme(color_scheme_seed=self.palette.accent)
        except Exception:
            pass
        self.page.bgcolor = self.palette.page_bg
        if update:
            self.page.update()

    def theme_mode_handler(self, mode):
        async def select(_):
            if mode == self.theme_mode:
                return
            try:
                self.store.set_theme(mode=mode)
            except (OSError, ValueError, Timeout) as exc:
                self.notify("Theme preference could not be saved", str(exc))
                return
            self.theme_mode = mode
            self.apply_theme(update=False)
            self.render()

        return select

    def theme_accent_handler(self, accent):
        async def select(_):
            if accent == self.theme_accent:
                return
            try:
                self.store.set_theme(accent=accent)
            except (OSError, ValueError, Timeout) as exc:
                self.notify("Theme preference could not be saved", str(exc))
                return
            self.theme_accent = accent
            self.apply_theme(update=False)
            self.render()

        return select

    @property
    def data(self):
        return self.store.data

    def mount(self):
        self.page.on_resize = self.resize
        self.responsive(self.page.width)
        self.render(update=False)
        self.page.add(self.shell)

    async def resize(self, _):
        if self.responsive(self.page.width):
            self.page.update()

    def responsive(self, width):
        compact = self.is_mobile or bool(width and width < 800)
        if compact == self.single_column:
            return False
        self.single_column = compact
        self.sidebar.visible = not compact
        self.small_navigation.visible = compact
        self.export_label.visible = not compact
        return True

    async def navigate(self, section):
        self.section = section
        self.render()

    def t(self, phrase):
        return translate(self.language, phrase)

    def language_handler(self, code):
        async def select(_):
            if code == self.language:
                return
            try:
                self.store.set_language(code)
            except (OSError, ValueError, Timeout) as exc:
                self.notify("Language preference could not be saved", str(exc))
                return
            self.language = code
            self.render()

        return select

    async def show_start_here(self, _):
        self.notify("Start Here", self.t("Add a paper, set chapter targets, and track your deadlines."))

    def render(self, *, update=True):
        label, _, description = SECTIONS[self.section]
        # Refresh the shell chrome in the current palette on every render, so a
        # theme switch recolours the sidebar and top bar as well as the screens.
        self.sidebar.bgcolor = self.palette.nav
        self.bar.bgcolor = self.palette.card
        self.language_menu.icon_color = self.palette.accent
        self.theme_menu.icon_color = self.palette.accent
        self.export_label.color = self.palette.accent
        for control in self.export_menu.content.controls:
            if isinstance(control, ft.Icon):
                control.color = self.palette.accent
        self.shell.rtl = self.language in ("ar", "ur")
        self.breadcrumb.value = f"{self.t('Workspace')} / {self.t(label)}"
        self.small_navigation.tooltip = self.t("Workspace")
        self.small_navigation.items = [
            ft.PopupMenuItem(content=self.t(name), icon=icon, on_click=self.navigation_handler(key))
            for key, (name, icon, _) in SECTIONS.items()
        ]
        self.language_menu.tooltip = f"{self.t('Language')}: {LANGUAGES[self.language]}"
        self.language_menu.items = [
            ft.PopupMenuItem(
                content=name, checked=code == self.language, key=f"locale-{code}",
                on_click=self.language_handler(code),
            )
            for code, name in LANGUAGES.items()
        ]
        mode_names = {"light": "Light", "dark": "Dark", "system": "System"}
        self.theme_menu.tooltip = f"Theme: {mode_names.get(self.theme_mode, self.theme_mode)} / {self.theme_accent}"
        self.theme_menu.items = [
            ft.PopupMenuItem(
                content=mode_names[mode], checked=mode == self.theme_mode,
                key=f"theme-mode-{mode}", on_click=self.theme_mode_handler(mode),
            )
            for mode in THEME_MODES
        ] + [
            ft.PopupMenuItem(content=accent, checked=accent == self.theme_accent,
                             key=f"theme-accent-{accent}", on_click=self.theme_accent_handler(accent))
            for accent in ACCENT_NAMES
        ]
        self.export_label.value = self.t("Export CSV")
        self.export_menu.tooltip = self.t("Export CSV")
        self.export_menu.items = [
            ft.PopupMenuItem(content=self.t(SECTIONS[key][0]), on_click=self.export_handler(key))
            for key in EXPORT_SECTIONS
        ]
        self.navigation.controls = [
            ft.TextButton(
                content=ft.Row([
                    ft.Icon(icon, size=17, color=self.palette.card),
                    ft.Text(self.t(label), size=13, color=self.palette.card, expand=True, max_lines=2),
                ], spacing=8),
                key=f"nav-{key}",
                style=ft.ButtonStyle(
                    bgcolor=self.palette.nav_active if self.section == key else self.palette.nav,
                    shape=ft.RoundedRectangleBorder(radius=8),
                    padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                ),
                on_click=self.navigation_handler(key),
            )
            for key, (label, icon, _) in SECTIONS.items()
        ]
        views = {
            "dashboard": self.dashboard, "papers": self.literature, "synthesis": self.synthesis,
            "gaps": self.gaps, "chapters": self.chapters, "meetings": self.meetings,
            "deadlines": self.deadlines,
        }
        editable_section = "papers" if self.section == "dashboard" else self.section
        header = [
            ft.Column([
                self.title(self.t("Research overview" if self.section == "dashboard" else label), size=31),
                self.caption(description),
            ], spacing=4),
        ]
        if editable_section in EDITOR_LABELS:
            header.append(self.button(
                self.t(EDITOR_LABELS[editable_section][0]),
                self.editor_handler(editable_section), ft.Icons.ADD, primary=True,
            ))
        self.body.controls = [
            ft.Row(header, alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            *([self.button(self.t("Start Here"), self.show_start_here)] if self.section == "dashboard" else []),
            *views[self.section](),
        ]
        if update:
            self.page.update()

    def navigation_handler(self, section):
        async def navigate(_):
            await self.navigate(section)
        return navigate

    def editor_handler(self, collection, row=None):
        async def edit(_):
            self.edit(collection, row)
        return edit

    def export_handler(self, collection, rows=None):
        async def export(_):
            self.export(collection, rows)
        return export

    def notify(self, heading, detail, csv_path=None):
        async def close(_):
            self.page.pop_dialog()
        actions = [ft.TextButton("OK", on_click=close)]
        if csv_path is not None and self.share_service is not None:
            async def share(_):
                try:
                    await self.share_service.share_files([
                        ft.ShareFile(path=str(csv_path), mime_type="text/csv"),
                    ])
                except Exception as exc:
                    self.notify("CSV could not be shared", str(exc))
            actions.append(self.button(self.t("Share CSV"), share, ft.Icons.SHARE_OUTLINED))
        self.page.show_dialog(ft.AlertDialog(
            modal=True, rtl=self.shell.rtl, title=self.title(self.t(heading), size=20),
            content=ft.Container(
                width=430, content=ft.Text(detail, selectable=True, color=self.palette.ink),
            ),
            actions=actions,
        ))

    def export(self, collection, rows=None):
        try:
            path = self.store.export(collection, rows)
        except OSError as exc:
            self.notify("Export could not be saved", str(exc))
        else:
            count = len(self.data[collection] if rows is None else rows)
            self.notify("CSV saved", f"{count:,} records\n\n{path}", csv_path=path)

    def actions(self, collection, row, label):
        async def remove(_):
            self.confirm_delete(collection, row, label)

        return ft.Row([
            ft.IconButton(
                ft.Icons.EDIT_OUTLINED, tooltip=f"{self.t('Edit')} {label}", icon_color=self.palette.accent,
                on_click=self.editor_handler(collection, row),
            ),
            ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip=f"{self.t('Delete')} {label}", icon_color=self.palette.red, on_click=remove),
        ], spacing=0)

    def confirm_delete(self, collection, row, label):
        async def cancel(_):
            self.page.pop_dialog()

        async def delete(_):
            try:
                self.store.delete(collection, row["id"])
            except (OSError, ValueError, Timeout) as exc:
                error.value = str(exc)
                self.page.update()
                return
            self.page.pop_dialog()
            self.render()

        error = ft.Text("", color=self.palette.red)
        self.page.show_dialog(ft.AlertDialog(
            modal=True, rtl=self.shell.rtl, title=self.title(self.t("Delete record"), size=20),
            content=ft.Column([ft.Text(f"{self.t('Delete')} “{label}”?"), error], tight=True),
            actions=[ft.TextButton(self.t("Cancel"), on_click=cancel), self.button(self.t("Delete"), delete)],
        ))

    def edit(self, collection, row=None):
        fields = FIELDS[collection]
        controls = {}
        suggestions = themes_in(self.data["papers"])
        defaults = {"year": date.today().year, "date": date.today().isoformat(), "target": 0, "actual": 0}
        for index, field in enumerate(fields):
            value = row[field.key] if row is not None else defaults.get(field.key, "")
            if field.kind == "choice":
                control = ft.Dropdown(
                    label=self.t(field.label), options=[ft.DropdownOption(key=item, text=self.t(item)) for item in field.options],
                    value=value or field.options[0],
                )
            else:
                control = ft.TextField(
                    label=self.t(field.label), value=str(value), autofocus=index == 0,
                    multiline=field.kind == "notes", min_lines=2 if field.kind == "notes" else None,
                    max_lines=4 if field.kind == "notes" else 1,
                    hint_text="YYYY-MM-DD" if field.kind == "date" else None,
                    keyboard_type=ft.KeyboardType.NUMBER if field.kind in ("year", "count") else None,
                )
            controls[field.key] = control
        form_controls = []
        for field in fields:
            control = controls[field.key]
            if field.kind == "theme":
                async def apply_theme(event):
                    control = controls["theme"]
                    control.value = event.control.value
                    control.error_text = None
                    self.page.update()

                form_controls.append(ft.Row([
                    ft.Container(control, expand=True),
                    ft.Dropdown(
                        label="Use existing theme", width=158, on_select=apply_theme,
                        options=[ft.DropdownOption(item) for item in suggestions],
                    ),
                ]))
            else:
                form_controls.append(control)
        error = ft.Text("", color=self.palette.red, selectable=True)

        async def save(_):
            values = {}
            for field in fields:
                control = controls[field.key]
                try:
                    values[field.key] = field_value(field, control.value or "")
                    control.error_text = None
                except ValueError as exc:
                    control.error_text = str(exc)
            if len(values) != len(fields):
                self.page.update()
                return
            try:
                self.store.save(collection, values, row["id"] if row else None)
            except (OSError, ValueError, Timeout) as exc:
                error.value = str(exc)
                self.page.update()
                return
            self.page.pop_dialog()
            self.render()

        async def cancel(_):
            self.page.pop_dialog()

        self.page.show_dialog(ft.AlertDialog(
            modal=True, rtl=self.shell.rtl, title=self.title(self.t(EDITOR_LABELS[collection][int(row is not None)]), size=21),
            content=ft.Container(
                width=505, height=min(510, max(145, len(fields) * 74), max(110, (self.page.height or 850) - 165)),
                content=ft.Column([*form_controls, error], spacing=10, scroll=ft.ScrollMode.AUTO),
            ),
            actions=[ft.TextButton(self.t("Cancel"), on_click=cancel), self.button(self.t("Save changes"), save, primary=True)],
        ))

    def dashboard(self):
        statuses, theme_counts = paper_counts(self.data["papers"])
        total_papers = len(self.data["papers"])
        target, actual, remaining, ratio = thesis_totals(self.data["chapters"])
        upcoming, overdue = upcoming_deadlines(self.data["deadlines"])
        if upcoming:
            next_deadline = upcoming[0]
            days = days_until(next_deadline["date"])
            time_left = self.t("Today") if days == 0 else f"{days} {'day' if days == 1 else 'days'}"
            deadline_note = next_deadline["title"]
        else:
            time_left = "—"
            deadline_note = f"{overdue} overdue" if overdue else "No upcoming deadlines"

        definitions = (
            ("Papers tracked", f"{total_papers:,}", f"Across {len(theme_counts)} research themes", ft.Icons.MENU_BOOK_OUTLINED, self.palette.soft),
            ("Read or cited", f'{statuses["Read"] + statuses["Cited"]:,}', f'{statuses["Cited"]:,} already cited', ft.Icons.DONE_ALL, self.palette.tint_green),
            ("Words written", f"{actual:,}", f"{ratio:.1%} of {target:,} target words", ft.Icons.DESCRIPTION_OUTLINED, self.palette.soft),
            ("Next deadline", time_left, deadline_note, ft.Icons.CALENDAR_TODAY_OUTLINED, self.palette.tint_amber),
        )
        metrics = ft.ResponsiveRow([
            self.card(ft.Column([
                ft.Container(ft.Icon(icon, color=self.palette.accent, size=18), bgcolor=tint, border_radius=8, padding=8),
                self.caption(self.t(label)), self.title(value, size=26), self.caption(note),
            ], spacing=5), col={"xs": 6, "lg": 3})
            for label, value, note, icon, tint in definitions
        ], spacing=11, run_spacing=11)

        segments = [
            ft.Container(bgcolor=color, expand=statuses[status], height=22, tooltip=f"{self.t(status)}: {statuses[status]}")
            for status, color in zip(STATUSES, self.palette.status_colors) if statuses[status]
        ]
        reading_plot = ft.Container(
            ft.Row(segments, spacing=0) if segments else ft.Container(bgcolor=self.palette.soft, height=22),
            height=22, border_radius=8, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
        legend = [
            ft.Row([
                ft.Container(bgcolor=color, width=9, height=9, border_radius=5),
                ft.Container(self.caption(self.t(status)), expand=True), self.title(f"{statuses[status]:,}", size=13),
            ], spacing=8)
            for status, color in zip(STATUSES, self.palette.status_colors)
        ]
        reading = self.card(ft.Column([
            self.title(self.t("Reading status")), self.caption(f"{total_papers:,} total papers"), reading_plot, *legend,
        ], spacing=9), col={"xs": 12, "md": 6})

        max_count = max(5, *theme_counts.values()) if theme_counts else 5
        themes = themes_in(self.data["papers"])
        themes_panel = self.card(ft.Column([
            self.title(self.t("Papers by theme")), self.caption("Coverage across your research areas"),
            *[
                ft.Row([
                    ft.Container(self.caption(theme), width=125),
                    ft.Container(self.progress(theme_counts[theme] / max_count, theme, self.palette.bar), expand=True),
                    ft.Container(self.title(f"{theme_counts[theme]:,}", size=13), width=27),
                ], spacing=8)
                for theme in themes
            ],
        ], spacing=11), col={"xs": 12, "md": 6})
        charts = ft.ResponsiveRow([reading, themes_panel], spacing=11, run_spacing=11)

        chapter_summary = self.card(ft.Column([
            ft.Row([self.title(self.t("Thesis progress")), self.button(self.t("Chapters"), self.navigation_handler("chapters"))],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            *self.word_progress(actual, target, remaining, ratio),
        ], spacing=10), col={"xs": 12, "md": 6})
        deadline_rows = [
            ft.Row([
                ft.Icon(ft.Icons.CALENDAR_TODAY_OUTLINED, size=16, color=self.palette.accent),
                ft.Container(ft.Text(row["title"], size=13, color=self.palette.ink), expand=True),
                self.caption(short_date(row["date"])),
            ], spacing=7)
            for row in upcoming[:3]
        ]
        if not upcoming:
            deadline_rows.append(self.caption("No upcoming deadlines."))
        if overdue:
            deadline_rows.append(ft.Text(f"{overdue} overdue {'deadline' if overdue == 1 else 'deadlines'}", color=self.palette.red))
        deadline_summary = self.card(ft.Column([
            ft.Row([self.title(self.t("Upcoming deadlines")), self.button(self.t("View all"), self.navigation_handler("deadlines"))],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            *deadline_rows,
        ], spacing=9), col={"xs": 12, "md": 6})
        return [metrics, charts, ft.ResponsiveRow([chapter_summary, deadline_summary], spacing=11, run_spacing=11)]

    def word_progress(self, actual, target, remaining, ratio):
        return [
            ft.Row([
                self.title(f"{actual:,} / {target:,} words", size=20), ft.Text(f"{ratio:.1%}", color=self.palette.accent),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            self.progress(ratio, "Overall thesis progress"),
            self.caption(f"{remaining:,} words remaining"),
        ]

    def matching_papers(self):
        return filter_papers(self.data["papers"], self.query, self.status, self.theme)

    def literature(self):
        theme_options = themes_in(self.data["papers"])
        if self.theme and self.theme not in theme_options:
            theme_options.append(self.theme)
        results = ft.Column(spacing=9)

        async def search(event):
            self.query = event.control.value
            self.paper_page = 0
            show_results()
            self.page.update()

        async def filter_by_status(event):
            self.status = event.control.value
            self.paper_page = 0
            show_results()
            self.page.update()

        async def filter_by_theme(event):
            self.theme = event.control.value
            self.paper_page = 0
            show_results()
            self.page.update()

        async def export_results(_):
            self.export("papers", self.matching_papers())

        def turn_page(delta):
            async def turn(_):
                self.paper_page += delta
                show_results()
                self.page.update()
            return turn

        def show_results():
            papers = self.matching_papers()
            number_of_pages = max(1, (len(papers) + PAGE_SIZE - 1) // PAGE_SIZE)
            self.paper_page = min(number_of_pages - 1, max(0, self.paper_page))
            first = self.paper_page * PAGE_SIZE
            last = min(first + PAGE_SIZE, len(papers))
            info = f"{len(papers):,} of {len(self.data['papers']):,} papers"
            if number_of_pages > 1:
                info += f" · Showing {first + 1:,}–{last:,}"
            results.controls = [self.caption(info)]
            if not papers:
                results.controls.append(self.empty("No papers match your search and filters."))
                return
            results.controls.append(self.card(self.paper_table(papers[first:last], editable=True), padding=0))
            if number_of_pages > 1:
                results.controls.append(ft.Row([
                    ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Previous page", on_click=turn_page(-1), disabled=not self.paper_page),
                    self.caption(f"Page {self.paper_page + 1:,} of {number_of_pages:,}"),
                    ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Next page", on_click=turn_page(1),
                                  disabled=self.paper_page + 1 >= number_of_pages),
                ], alignment=ft.MainAxisAlignment.END))

        filters = self.card(ft.Row([
            ft.TextField(
                label=self.t("Search papers"), value=self.query, prefix_icon=ft.Icons.SEARCH,
                on_change=search, width=210, dense=True,
            ),
            ft.Dropdown(
                label=self.t("Status"), value=self.status, width=143, on_select=filter_by_status, dense=True,
                options=[ft.DropdownOption(key="", text=self.t("All statuses")), *[ft.DropdownOption(key=status, text=self.t(status)) for status in STATUSES]],
            ),
            ft.Dropdown(
                label=self.t("Theme"), value=self.theme, width=162, on_select=filter_by_theme, dense=True,
                options=[ft.DropdownOption(key="", text=self.t("All themes")), *[ft.DropdownOption(theme) for theme in theme_options]],
            ),
            self.button(self.t("Export results"), export_results, ft.Icons.DOWNLOAD_OUTLINED),
        ], wrap=True, run_spacing=9), padding=13)
        show_results()
        return [filters, self.caption("Sample papers are fictional."), results]

    def paper_table(self, papers, *, editable):
        labels = ["Paper", "Method", "Key finding", "Relevance", "Status"]
        if editable:
            labels = ["Paper", "Journal", "Theme", *labels[1:], "Actions"]
        rows = []
        for paper in papers:
            reference = ft.Column([
                ft.Text(paper["title"], size=13, color=self.palette.ink, weight=ft.FontWeight.W_600,
                        max_lines=2, overflow=ft.TextOverflow.ELLIPSIS, tooltip=paper["title"]),
                self.caption(f"{paper['author']} · {paper['year']}", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            ], spacing=3, alignment=ft.MainAxisAlignment.CENTER)
            status = paper["status"]
            cells = [self.cell(reference, 214)]
            if editable:
                cells.extend([self.cell(paper["journal"], 120), self.cell(paper["theme"], 109)])
            cells.extend([
                self.cell(paper["method"], 112), self.cell(paper["finding"], 195), self.cell(paper["relevance"], 170),
                self.cell(self.pill(self.t(status), self.palette.pale_status[STATUSES.index(status)])),
            ])
            if editable:
                cells.append(self.cell(self.actions("papers", paper, paper["title"])))
            rows.append(ft.DataRow(cells=cells))
        return self.data_table([self.t(label) for label in labels], rows)

    def synthesis(self):
        grouped = {}
        for paper in self.data["papers"]:
            grouped.setdefault(paper["theme"], []).append(paper)
        return [
            self.card(ft.Column([
                ft.Row([self.title(theme), self.pill(f"{len(grouped[theme]):,} papers")]),
                self.paper_table(grouped[theme], editable=False),
            ], spacing=10))
            for theme in themes_in(self.data["papers"]) if theme in grouped
        ] or [self.empty("Add a paper to populate your synthesis matrix.")]

    def gaps(self):
        return [
            self.card(ft.Column([
                ft.Row([
                    ft.Container(ft.Column([self.title(row["title"]), self.caption(row["theme"])], spacing=3), expand=True),
                    self.pill(self.t(row["status"])), self.actions("gaps", row, row["title"]),
                ]),
                self.note("Evidence or limitation", row["evidence"]),
                self.note("Research opportunity", row["opportunity"]),
            ], spacing=10))
            for row in self.data["gaps"]
        ] or [self.empty("No research gaps recorded.")]

    def note(self, label, value):
        return ft.Column([self.title(label, size=13), ft.Text(value or "—", selectable=True, size=14, color=self.palette.ink)], spacing=4)

    def chapters(self):
        target, actual, remaining, ratio = thesis_totals(self.data["chapters"])
        rows = []
        for row in self.data["chapters"]:
            target_words = row["target"]
            actual_words = row["actual"]
            name = row["title"]
            if target_words:
                chapter_ratio = actual_words / target_words
                completion = ft.Column([
                    self.progress(chapter_ratio, name), self.caption(f"{chapter_ratio:.1%}"),
                ], alignment=ft.MainAxisAlignment.CENTER, spacing=4)
            else:
                completion = self.caption("No target")
            rows.append(ft.DataRow(cells=[
                self.cell(name, 135), self.cell(f"{actual_words:,}", 69), self.cell(f"{target_words:,}", 69),
                self.cell(f"{max(0, target_words - actual_words):,}", 69),
                self.cell(completion, 86), self.cell(self.actions("chapters", row, name)),
            ]))

        return [
            self.card(ft.Column([self.title(self.t("Overall progress")), *self.word_progress(actual, target, remaining, ratio)], spacing=10)),
            self.card(self.data_table([self.t(label) for label in ("Chapter", "Written", "Target", "Remaining", "Progress", "Actions")], rows), padding=0)
            if rows else self.empty("Add a chapter to start tracking your word count."),
        ]

    def meetings(self):
        return [
            self.card(ft.Column([
                ft.Row([
                    ft.Container(ft.Column([self.title(row["supervisor"]), self.caption(short_date(row["date"]))], spacing=3), expand=True),
                    self.actions("meetings", row, row["supervisor"] + " meeting"),
                ]),
                self.note("Meeting notes", row["notes"]),
                self.note("Follow-up actions", row["actions"]),
            ], spacing=10))
            for row in sorted(self.data["meetings"], key=lambda row: row["date"], reverse=True)
        ] or [self.empty("No meetings logged.")]

    def deadlines(self):
        def toggle_deadline(row):
            async def toggle(event):
                try:
                    self.store.save("deadlines", {"done": event.control.value}, row["id"])
                except (OSError, ValueError, Timeout) as exc:
                    event.control.value = row["done"]
                    self.notify("Deadline could not be saved", str(exc))
                    self.page.update()
                    return
                self.render()
            return toggle

        rows = []
        today = date.today()
        for row in sorted(self.data["deadlines"], key=lambda row: (row["done"], row["date"])):
            days = days_until(row["date"], today)
            if row["done"]:
                status, color = "Complete", self.palette.tint_green
            elif days < 0:
                status, color = f"{abs(days)} d overdue", "#FBE9EA" if not self.palette.dark else "#3A2326"
            else:
                status, color = f"In {days} d" if days else "Due today", self.palette.soft
            rows.append(ft.DataRow(cells=[
                self.cell(ft.Checkbox(value=row["done"], tooltip=f"Mark complete: {row['title']}", on_change=toggle_deadline(row))),
                self.cell(row["title"], 155), self.cell(short_date(row["date"]), 110),
                self.cell(self.pill(self.t(status), color), 105), self.cell(self.actions("deadlines", row, row["title"])),
            ]))
        return [
            self.card(self.data_table([self.t(label) for label in ("Done", "Milestone", "Due date", "Status", "Actions")], rows), padding=0)
        ] if rows else [self.empty("No deadlines recorded.")]


def enable_mobile_fullscreen(page: ft.Page) -> None:
    """Hide the status bar on a phone so the app uses the complete screen.

    The built-in fullscreen switch hides the system bars; swiping down from
    the top brings them back for a moment (immersive-sticky behaviour) and
    they hide again on their own. Guarded so nothing breaks on desktop, web,
    or a build where the switch is not available.
    """
    try:
        window = getattr(page, "window", None)
        if window is not None and hasattr(window, "full_screen"):
            window.full_screen = True
    except Exception:
        pass
    try:
        if hasattr(page, "full_screen"):
            page.full_screen = True
    except Exception:
        pass


def init_page(page: ft.Page, data_dir: Path | None = None):
    page.title = "PhD Research Dashboard"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=PURPLE)
    page.bgcolor = PAGE_BG
    page.padding = 0
    is_mobile = page.platform in MOBILE
    if is_mobile and not page.web:
        enable_mobile_fullscreen(page)
    if not page.web and not is_mobile:
        page.window.width = 1200
        page.window.height = 850
        page.window.min_width = 650
        page.window.min_height = 540

    if data_dir is None:
        data_dir = Path(os.getenv("FLET_APP_STORAGE_DATA") or Path.cwd()) if is_mobile else default_data_dir()

    try:
        store = WorkspaceStore(data_dir)
    except (OSError, ValueError, Timeout) as exc:
        page.add(ft.Container(
            padding=24, content=ft.Column([
                title("Workspace could not be opened", size=24),
                ft.Text(str(exc), selectable=True),
                caption(f"Data folder: {data_dir}"),
                caption("Close the app, restore access or check the workspace JSON, then reopen the app."),
            ]),
        ))
        return

    ResearchDesk(page, store).mount()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PhD Research Dashboard")
    parser.add_argument("--data-dir", type=Path, help="Override the local workspace directory.")
    # The packaged Flet launcher supplies build metadata on mobile.
    parser.add_argument("--build-version", help=argparse.SUPPRESS)
    parser.add_argument("--build-number", help=argparse.SUPPRESS)
    args = parser.parse_args()

    async def main(page: ft.Page):
        init_page(page, args.data_dir)

    ft.run(main, host="127.0.0.1")
