import { useEffect, useState, type ReactNode } from 'react'
import {
  ArrowRight, BookOpen, CalendarDays, ChevronDown, Download, Globe, GraduationCap,
  LayoutDashboard, ListChecks, MessageSquareText, Pencil, Plus, Search, Table2, Target, Trash2,
} from 'lucide-react'
import Dashboard, { number, Progress, statusClass } from './Dashboard'
import Editor, { type EditorState } from './Editor'
import {
  dateLabel, daysUntil, downloadCsv, localDate, put, STATUSES, STORAGE_KEY, THEMES, thesisTotals,
  type Chapter, type Deadline, type Gap, type Meeting, type Paper, type Status, type Workspace,
} from './model'
import { sampleWorkspace } from './sample'
import { upgradeSampleDeadlines } from './sampleDeadlines'
import { LANGUAGE_KEY, languages, readLanguage, translation, type Language } from './locale'

const pages = {
  dashboard: { label: 'Dashboard', icon: LayoutDashboard, description: 'Track the progress of your literature review and thesis in one place.' },
  literature: { label: 'Literature Tracker', icon: BookOpen, description: 'Organize papers, track your reading and record what each study contributes.' },
  synthesis: { label: 'Synthesis Matrix', icon: Table2, description: 'Compare methods, findings and relevance within each research theme.' },
  gaps: { label: 'Gap Analysis', icon: Target, description: 'Record gaps in the literature and turn them into research opportunities.' },
  chapters: { label: 'Chapter Tracker', icon: ListChecks, description: 'Set chapter word targets and track how much you have written.' },
  supervision: { label: 'Supervisor Log', icon: MessageSquareText, description: 'Record meeting notes and follow-up actions.' },
  deadlines: { label: 'Deadlines', icon: CalendarDays, description: 'Plan thesis milestones and mark them complete.' },
}

type Page = keyof typeof pages
type Collection = Exclude<keyof Workspace, 'sampleDeadlineRevision'>
const gapStatuses = ['Open', 'Investigating', 'Addressed']
const value = (form: FormData, key: string) => String(form.get(key) ?? '').trim()

function initialWorkspace(): { data: Workspace; error: string } {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return { data: sampleWorkspace(), error: '' }
    const saved: Workspace = JSON.parse(raw)
    if (!saved || !(['papers', 'chapters', 'gaps', 'deadlines', 'meetings'] as const)
      .every(key => Array.isArray(saved[key]))) throw new Error('Unexpected workspace format')
    return { data: upgradeSampleDeadlines(saved), error: '' }
  } catch {
    return { data: sampleWorkspace(), error: 'The saved workspace could not be loaded. Sample data is shown. Reload after restoring browser storage to save again.' }
  }
}

function paperRows(papers: Paper[]) {
  return [
    ['Author', 'Year', 'Title', 'Journal', 'Theme', 'Method', 'Key finding', 'Relevance', 'Status'],
    ...papers.map(p => [p.author, p.year, p.title, p.journal, p.theme, p.method, p.finding, p.relevance, p.status]),
  ]
}

function Empty({ children }: { children: ReactNode }) {
  return <p className="empty">{children}</p>
}

export default function App() {
  const [saved] = useState(initialWorkspace)
  const [data, setData] = useState(saved.data)
  const [storageError, setStorageError] = useState(saved.error)
  const [page, setPage] = useState<Page>('dashboard')
  const [language, setLanguage] = useState(readLanguage)
  const t = translation(language)
  const [editor, setEditor] = useState<EditorState | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [theme, setTheme] = useState('')
  const [today, setToday] = useState(localDate)

  useEffect(() => {
    if (saved.error) return
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
      setStorageError('')
    } catch {
      setStorageError('Browser storage is unavailable. Changes are kept for this session. Export a CSV to keep a copy.')
    }
  }, [data, saved.error])

  useEffect(() => {
    const update = () => setToday(localDate())
    const timer = window.setInterval(update, 60_000)
    window.addEventListener('focus', update)
    return () => {
      window.clearInterval(timer)
      window.removeEventListener('focus', update)
    }
  }, [])

  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dir = language === 'ar' || language === 'ur' ? 'rtl' : 'ltr'
  }, [language])

  function changeLanguage(next: Language) {
    setLanguage(next)
    try {
      localStorage.setItem(LANGUAGE_KEY, next)
    } catch {
      // The display language can still change for the current session.
    }
  }

  const themes = [...new Set([...THEMES, ...data.papers.map(paper => paper.theme)])]
  const visiblePapers = data.papers.filter(p =>
    (!status || p.status === status) && (!theme || p.theme === theme)
    && [p.author, p.year, p.title, p.journal, p.theme, p.method, p.finding, p.relevance, p.status]
      .some(field => String(field).toLowerCase().includes(search.trim().toLowerCase())),
  )

  function upsert<K extends Collection>(key: K, record: Workspace[K][number]) {
    setData(current => ({ ...current, [key]: put(current[key] as Workspace[K][number][], record) }))
  }

  function remove(key: Collection, id: string, label: string) {
    if (!window.confirm(`${t("Delete")} “${label}”?`)) return
    setData(current => ({ ...current, [key]: current[key].filter(row => row.id !== id) }))
  }

  function editPaper(p?: Paper) {
    setEditor({
      title: p ? 'Edit paper' : 'Add paper',
      fields: [
        { name: 'title', label: 'Paper title', value: p?.title, required: true },
        { name: 'author', label: 'Author', value: p?.author, required: true },
        { name: 'year', label: 'Year', type: 'number', value: p?.year ?? new Date().getFullYear(), min: 1, max: 9999, required: true },
        { name: 'journal', label: 'Journal', value: p?.journal },
        { name: 'theme', label: 'Theme', type: 'suggest', options: themes, value: p?.theme, required: true },
        { name: 'method', label: 'Method', value: p?.method },
        { name: 'status', label: 'Status', type: 'select', options: STATUSES, value: p?.status ?? 'To Read' },
        { name: 'finding', label: 'Key finding', type: 'textarea', value: p?.finding },
        { name: 'relevance', label: 'Relevance', type: 'textarea', value: p?.relevance },
      ],
      save: form => upsert('papers', {
        id: p?.id ?? crypto.randomUUID(), title: value(form, 'title'),
        author: value(form, 'author'), year: Number(value(form, 'year')),
        journal: value(form, 'journal'), theme: value(form, 'theme'), method: value(form, 'method'),
        finding: value(form, 'finding'), relevance: value(form, 'relevance'), status: value(form, 'status') as Status,
      }),
    })
  }

  function editChapter(chapter?: Chapter) {
    setEditor({
      title: chapter ? 'Edit chapter' : 'Add chapter',
      fields: [
        { name: 'title', label: 'Chapter title', value: chapter?.title, required: true },
        { name: 'target', label: 'Target words', type: 'number', min: 0, value: chapter?.target ?? 0, required: true },
        { name: 'actual', label: 'Words written', type: 'number', min: 0, value: chapter?.actual ?? 0, required: true },
      ],
      save: form => upsert('chapters', {
        id: chapter?.id ?? crypto.randomUUID(), title: value(form, 'title'),
        target: Number(value(form, 'target')), actual: Number(value(form, 'actual')),
      }),
    })
  }

  function editGap(gap?: Gap) {
    setEditor({
      title: gap ? 'Edit research gap' : 'Add research gap',
      fields: [
        { name: 'title', label: 'Gap title', value: gap?.title, required: true },
        { name: 'theme', label: 'Theme', type: 'suggest', options: themes, value: gap?.theme, required: true },
        { name: 'status', label: 'Status', type: 'select', options: gapStatuses, value: gap?.status },
        { name: 'evidence', label: 'Evidence or limitation', type: 'textarea', value: gap?.evidence },
        { name: 'opportunity', label: 'Research opportunity', type: 'textarea', value: gap?.opportunity },
      ],
      save: form => upsert('gaps', {
        id: gap?.id ?? crypto.randomUUID(), title: value(form, 'title'), theme: value(form, 'theme'),
        status: value(form, 'status'), evidence: value(form, 'evidence'), opportunity: value(form, 'opportunity'),
      }),
    })
  }

  function editDeadline(deadline?: Deadline) {
    setEditor({
      title: deadline ? 'Edit deadline' : 'Add deadline',
      fields: [
        { name: 'title', label: 'Milestone', value: deadline?.title, required: true },
        { name: 'date', label: 'Due date', type: 'date', value: deadline?.date ?? today, required: true },
      ],
      save: form => upsert('deadlines', {
        id: deadline?.id ?? crypto.randomUUID(), title: value(form, 'title'), date: value(form, 'date'), done: deadline?.done ?? false,
      }),
    })
  }

  function editMeeting(meeting?: Meeting) {
    setEditor({
      title: meeting ? 'Edit meeting' : 'Log meeting',
      fields: [
        { name: 'supervisor', label: 'Supervisor', value: meeting?.supervisor, required: true },
        { name: 'date', label: 'Meeting date', type: 'date', value: meeting?.date ?? today, required: true },
        { name: 'notes', label: 'Meeting notes', type: 'textarea', value: meeting?.notes },
        { name: 'actions', label: 'Follow-up actions', type: 'textarea', value: meeting?.actions },
      ],
      save: form => upsert('meetings', {
        id: meeting?.id ?? crypto.randomUUID(), supervisor: value(form, 'supervisor'),
        date: value(form, 'date'), notes: value(form, 'notes'), actions: value(form, 'actions'),
      }),
    })
  }

  function exportData(key: Collection) {
    switch (key) {
      case 'papers': downloadCsv('literature-tracker', paperRows(data.papers)); break
      case 'chapters': downloadCsv('chapter-tracker', [['Chapter', 'Target words', 'Words written'], ...data.chapters.map(c => [c.title, c.target, c.actual])]); break
      case 'gaps': downloadCsv('gap-analysis', [['Gap', 'Theme', 'Evidence', 'Opportunity', 'Status'], ...data.gaps.map(g => [g.title, g.theme, g.evidence, g.opportunity, g.status])]); break
      case 'deadlines': downloadCsv('deadlines', [['Milestone', 'Due date', 'Completed'], ...data.deadlines.map(d => [d.title, d.date, d.done])]); break
      case 'meetings': downloadCsv('supervisor-log', [['Date', 'Supervisor', 'Notes', 'Follow-up actions'], ...data.meetings.map(m => [m.date, m.supervisor, m.notes, m.actions])]); break
    }
  }

  function actions(label: string, edit: () => void, deleteRow: () => void) {
    return <div className="row-actions">
      <button className="icon-button" type="button" aria-label={t('Edit') + ' ' + label} title={t('Edit')} onClick={edit}><Pencil size={16} /></button>
      <button className="icon-button delete" type="button" aria-label={t('Delete') + ' ' + label} title={t('Delete')} onClick={deleteRow}><Trash2 size={16} /></button>
    </div>
  }

  const primaryActions: Partial<Record<Page, [string, () => void]>> = {
    dashboard: ['Add paper', () => editPaper()],
    literature: ['Add paper', () => editPaper()],
    gaps: ['Add gap', () => editGap()],
    chapters: ['Add chapter', () => editChapter()],
    supervision: ['Log meeting', () => editMeeting()],
    deadlines: ['Add deadline', () => editDeadline()],
  }
  const action = primaryActions[page]
  const totals = thesisTotals(data.chapters)

  return <div className="workspace">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><GraduationCap size={24} /></div><div><strong>Research Desk</strong><small>PhD workspace</small></div></div>
      <nav aria-label={t("Workspace")}>
        {(Object.keys(pages) as Page[]).map(key => {
          const item = pages[key]
          return <button key={key} aria-current={page === key ? 'page' : undefined} onClick={() => setPage(key)}><item.icon size={18} /><span>{t(item.label)}</span></button>
        })}
      </nav>
      <div className="local-note"><i /> Browser-local workspace</div>
    </aside>
    <main>
      <header className="topbar">
        <div className="breadcrumb"><span>{t("Workspace")}</span><ArrowRight size={13} /><strong>{t(pages[page].label)}</strong></div>
        <div className="topbar-actions">
          <label className="language-select">
            <Globe size={16} aria-hidden="true" />
            <select aria-label={t("Language")} value={language}
              onChange={event => changeLanguage(event.target.value as Language)}>
              {Object.entries(languages).map(([code, label]) => (
                <option lang={code} value={code} key={code}>{label}</option>
              ))}
            </select>
          </label>
        <details className="export">
          <summary className="button"><Download size={16} /> {t("Export CSV")} <ChevronDown size={14} /></summary>
          <div className="export-menu">
            {([['papers', 'Literature Tracker'], ['chapters', 'Chapter Tracker'], ['gaps', 'Gap Analysis'], ['deadlines', 'Deadlines'], ['meetings', 'Supervisor Log']] as const)
              .map(([key, label]) => <button key={key} onClick={event => {
                exportData(key)
                const menu = event.currentTarget.closest('details')
                if (menu) { menu.open = false; menu.querySelector('summary')?.focus() }
              }}>{t(label)}</button>)}
          </div>
        </details>
        </div>
      </header>
      <div className="content">
        {storageError && <div className="alert" role="alert">{storageError}</div>}
        <div className="page-header">
          <div><h1>{t(page === 'dashboard' ? 'Research overview' : pages[page].label)}</h1><p>{pages[page].description}</p></div>
          {action && <button className="button primary" onClick={action[1]}><Plus size={18} /> {t(action[0])}</button>}
        </div>
        {page === 'dashboard' && <>
          <details className="card start-here">
            <summary>{t('Start Here')}</summary>
            <p>{t('Add a paper, set chapter targets, and track your deadlines.')}</p>
          </details>
          <Dashboard data={data} today={today} open={setPage} t={t} language={language} />
        </>}

        {page === 'literature' && <section className="card">
          <div className="toolbar">
            <label className="search-box"><Search size={18} /><input aria-label={t("Search papers")} placeholder={t("Search papers") + "…"} type="search" value={search} onChange={e => setSearch(e.target.value)} /></label>
            <select aria-label={language === "en" ? "Filter by status" : t("Status")} value={status} onChange={e => setStatus(e.target.value)}><option value="">{t("All statuses")}</option>{STATUSES.map(s => <option key={s} value={s}>{t(s)}</option>)}</select>
            <select aria-label={language === "en" ? "Filter by theme" : t("Theme")} value={theme} onChange={e => setTheme(e.target.value)}><option value="">{t("All themes")}</option>{(theme && !themes.includes(theme) ? [...themes, theme] : themes).map(t => <option key={t}>{t}</option>)}</select>
            <button className="button" onClick={() => downloadCsv('literature-results', paperRows(visiblePapers))}><Download size={16} /> {t("Export results")}</button>
          </div>
          <p className="table-count" role="status">{visiblePapers.length} of {data.papers.length} papers · Sample papers are fictional.</p>
          {visiblePapers.length ? <div className="table-wrap" tabIndex={0} role="region" aria-label="Literature results"><table>
            <thead><tr><th>Paper</th><th>Journal</th><th>{t("Theme")}</th><th>Method</th><th>Key finding</th><th>Relevance</th><th>{t("Status")}</th><th>{t("Actions")}</th></tr></thead>
            <tbody>{visiblePapers.map(p => <tr key={p.id}>
              <td className="paper-title"><strong>{p.title}</strong><small>{p.author} · {p.year}</small></td>
              <td>{p.journal}</td><td>{p.theme}</td><td>{p.method}</td><td>{p.finding}</td><td>{p.relevance}</td>
              <td><span className={'pill ' + statusClass(p.status)}>{t(p.status)}</span></td>
              <td>{actions(p.title, () => editPaper(p), () => remove('papers', p.id, p.title))}</td>
            </tr>)}</tbody>
          </table></div> : <Empty>No papers match your search and filters.</Empty>}
        </section>}

        {page === 'synthesis' && <div className="stack">
          {themes.map(theme => {
            const papers = data.papers.filter(p => p.theme === theme)
            return papers.length > 0 && <section key={theme} className="card">
              <div className="section-heading"><h2>{theme}</h2><span className="pill">{papers.length} {papers.length === 1 ? 'paper' : 'papers'}</span></div>
              <div className="table-wrap" tabIndex={0} role="region" aria-label={theme}><table>
                <thead><tr><th>Study</th><th>Method</th><th>Key finding</th><th>Relevance</th><th>{t("Status")}</th></tr></thead>
                <tbody>{papers.map(p => <tr key={p.id}>
                  <td className="paper-title"><strong>{p.title}</strong><small>{p.author} · {p.year}</small></td><td>{p.method}</td><td>{p.finding}</td><td>{p.relevance}</td><td><span className={'pill ' + statusClass(p.status)}>{t(p.status)}</span></td>
                </tr>)}</tbody>
              </table></div>
            </section>
          })}
          {!data.papers.length && <Empty>Add a paper to populate your synthesis matrix.</Empty>}
        </div>}

        {page === 'gaps' && <div className="stack">
          {data.gaps.map(g => <section className="card panel" key={g.id}>
            <div className="panel-heading"><div><h2>{g.title}</h2><p className="subtitle">{g.theme} · {t(g.status)}</p></div>
              {actions(g.title, () => editGap(g), () => remove('gaps', g.id, g.title))}
            </div>
            <dl className="notes"><div><dt>Evidence or limitation</dt><dd>{g.evidence || '—'}</dd></div><div><dt>Research opportunity</dt><dd>{g.opportunity || '—'}</dd></div></dl>
          </section>)}
          {!data.gaps.length && <Empty>No research gaps recorded.</Empty>}
        </div>}

        {page === 'chapters' && <div className="stack">
          <section className="card panel">
            <h2>{t("Overall progress")}</h2>
            <div className="thesis-summary"><span><strong>{number(totals.actual)}</strong> / {number(totals.target)} words</span><b>{totals.percent.toFixed(1)}%</b></div>
            <Progress value={totals.percent} label="Overall thesis progress" />
            <p className="remaining">{number(totals.remaining)} words remaining</p>
          </section>
          <section className="card">
            <div className="section-heading"><h2>{t("Chapters")}</h2></div>
            {data.chapters.length ? <div className="table-wrap" tabIndex={0} role="region" aria-label="Chapter progress"><table>
              <thead><tr><th>Chapter</th><th>Written</th><th>Target</th><th>Remaining</th><th>Progress</th><th>{t("Actions")}</th></tr></thead>
              <tbody>{data.chapters.map(c => {
                const percent = c.target ? c.actual / c.target * 100 : 0
                return <tr key={c.id}><td><strong>{c.title}</strong></td><td>{number(c.actual)}</td><td>{number(c.target)}</td><td>{number(Math.max(0, c.target - c.actual))}</td>
                  <td className="chapter-progress">{c.target ? <><Progress value={percent} label={c.title} /><span>{percent.toFixed(1)}%</span></> : 'No target'}</td>
                  <td>{actions(c.title, () => editChapter(c), () => remove('chapters', c.id, c.title))}</td></tr>
              })}</tbody>
            </table></div> : <Empty>Add a chapter to start tracking your word count.</Empty>}
          </section>
        </div>}

        {page === 'deadlines' && <section className="card">
            {data.deadlines.length ? <div className="table-wrap" tabIndex={0} role="region" aria-label={t("Deadlines")}><table>
              <thead><tr><th>Done</th><th>Milestone</th><th>Due date</th><th>{t("Status")}</th><th>{t("Actions")}</th></tr></thead>
              <tbody>{[...data.deadlines].sort((a, b) => Number(a.done) - Number(b.done) || a.date.localeCompare(b.date)).map(d => {
                const days = daysUntil(d.date, today)
                const dueLabel = days === 0 ? t('Due today') : days < 0 ? `${Math.abs(days)} d overdue` : `In ${days} d`
                return <tr key={d.id}><td><input type="checkbox" aria-label={'Mark complete: ' + d.title} checked={d.done} onChange={e => upsert('deadlines', { ...d, done: e.target.checked })} /></td>
                  <td><strong>{d.title}</strong></td><td>{dateLabel(d.date, language)}</td><td className={!d.done && days < 0 ? 'overdue' : ''}>{d.done ? t('Complete') : dueLabel}</td>
                  <td>{actions(d.title, () => editDeadline(d), () => remove('deadlines', d.id, d.title))}</td></tr>
              })}</tbody>
            </table></div> : <Empty>No deadlines recorded.</Empty>}
          </section>}
        {page === 'supervision' && <section className="card">
            {data.meetings.length ? <div className="table-wrap" tabIndex={0} role="region" aria-label="Supervisor meetings"><table>
              <thead><tr><th>Date</th><th>Supervisor</th><th>Meeting notes</th><th>Follow-up actions</th><th>{t("Actions")}</th></tr></thead>
              <tbody>{[...data.meetings].sort((a, b) => b.date.localeCompare(a.date)).map(m => <tr key={m.id}>
                <td>{dateLabel(m.date, language)}</td><td><strong>{m.supervisor}</strong></td><td>{m.notes}</td><td>{m.actions}</td>
                <td>{actions(m.supervisor + ' meeting', () => editMeeting(m), () => remove('meetings', m.id, m.supervisor + ' meeting'))}</td>
              </tr>)}</tbody>
            </table></div> : <Empty>No meetings logged.</Empty>}
          </section>}
      </div>
    </main>
    {editor && <Editor t={t} editor={editor} close={() => setEditor(null)} />}
  </div>
}
