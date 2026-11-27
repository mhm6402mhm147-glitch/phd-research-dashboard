import { useEffect, useMemo, useState } from 'react'
import type { Chapter, DashboardData, Deadline, Meeting, Paper, PaperStatus, Theme } from './types'
import { STATUSES, THEMES } from './types'
import { GAPS, SAMPLE_DATA, SYNTHESIS_MATRIX, daysUntil, formatDate, papersToCsv, wordTotals } from './data'

const STORAGE_KEY = 'phd-research-dashboard-v1'
type Tab = 'dashboard' | 'tracker' | 'synthesis' | 'gaps' | 'chapters' | 'supervisor' | 'start'

const TABS: { id: Tab; label: string }[] = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'tracker', label: 'Literature Tracker' },
  { id: 'synthesis', label: 'Synthesis Matrix' },
  { id: 'gaps', label: 'Gap Analysis' },
  { id: 'chapters', label: 'Chapter Tracker' },
  { id: 'supervisor', label: 'Supervisor Log & Deadlines' },
  { id: 'start', label: 'Start Here' },
]

function loadInitial(): DashboardData {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw) as DashboardData
      if (Array.isArray(parsed.papers) && Array.isArray(parsed.chapters)) return parsed
    }
  } catch {
    // fall through to sample data
  }
  return SAMPLE_DATA
}

function statusClass(s: PaperStatus) {
  if (s === 'Read') return 'badge read'
  if (s === 'Cited') return 'badge cited'
  if (s === 'To Read') return 'badge toread'
  return 'badge'
}

function downloadCsv(papers: Paper[]) {
  const blob = new Blob([papersToCsv(papers)], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'phd-literature-tracker.csv'
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}

const EMPTY_FORM: Omit<Paper, 'id'> = {
  author: '', year: new Date().getFullYear(), title: '', journal: '',
  theme: 'Other', method: '', keyFinding: '', relevance: 'Medium', status: 'To Read',
}

export default function App() {
  const [tab, setTab] = useState<Tab>('dashboard')
  const [data, setData] = useState<DashboardData>(loadInitial)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<'All' | PaperStatus>('All')
  const [themeFilter, setThemeFilter] = useState<'All' | Theme>('All')
  const [editingId, setEditingId] = useState<string | null>(null)
  const [form, setForm] = useState<Omit<Paper, 'id'>>(EMPTY_FORM)
  const [showForm, setShowForm] = useState(false)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)) } catch { /* storage full/blocked */ }
  }, [data])

  const totals = wordTotals(data.chapters)
  const pct = totals.pct.toFixed(1)

  const byStatus = useMemo(() => {
    const out: Record<PaperStatus, number> = { 'To Read': 0, Reading: 0, Read: 0, Cited: 0 }
    data.papers.forEach((p) => { out[p.status] += 1 })
    return out
  }, [data.papers])

  const byTheme = useMemo(() => {
    const out: Record<Theme, number> = { Diagnosis: 0, Imaging: 0, 'Clinical Prediction': 0, 'Ethics & Bias': 0, Deployment: 0, Other: 0 }
    data.papers.forEach((p) => { out[p.theme] += 1 })
    return out
  }, [data.papers])

  const sortedDeadlines = useMemo(
    () => [...data.deadlines].sort((a, b) => a.date.localeCompare(b.date)),
    [data.deadlines],
  )
  const nextDeadline = useMemo(() => {
    const upcoming = sortedDeadlines.filter((d) => daysUntil(d.date) >= 0)
    return upcoming[0] ?? sortedDeadlines[sortedDeadlines.length - 1] ?? null
  }, [sortedDeadlines])

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase()
    return data.papers.filter((p) => {
      if (statusFilter !== 'All' && p.status !== statusFilter) return false
      if (themeFilter !== 'All' && p.theme !== themeFilter) return false
      if (q && !`${p.title} ${p.author}`.toLowerCase().includes(q)) return false
      return true
    })
  }, [data.papers, search, statusFilter, themeFilter])

  function startAdd() {
    setForm(EMPTY_FORM); setEditingId(null); setShowForm(true)
  }
  function startEdit(p: Paper) {
    const { id: _id, ...rest } = p
    setForm(rest); setEditingId(p.id); setShowForm(true)
  }
  function savePaper(e: React.FormEvent) {
    e.preventDefault()
    if (!form.author.trim() || !form.title.trim()) { setNotice('Author and title are required.'); return }
    if (editingId) {
      setData((d) => ({ ...d, papers: d.papers.map((p) => (p.id === editingId ? { ...form, id: editingId } : p)) }))
      setNotice('Paper updated.')
    } else {
      const id = `p-${Date.now()}`
      setData((d) => ({ ...d, papers: [{ ...form, id }, ...d.papers] }))
      setNotice('Paper added.')
    }
    setShowForm(false); setEditingId(null); setForm(EMPTY_FORM)
  }
  function deletePaper(id: string) {
    if (!window.confirm('Delete this paper from the tracker?')) return
    setData((d) => ({ ...d, papers: d.papers.filter((p) => p.id !== id) }))
    setNotice('Paper deleted.')
  }
  function updateChapter(id: string, actual: number) {
    const safe = Number.isFinite(actual) ? Math.max(0, actual) : 0
    setData((d) => ({ ...d, chapters: d.chapters.map((c) => (c.id === id ? { ...c, actual: safe } : c)) }))
  }
  function loadSample() { setData(SAMPLE_DATA); setNotice('Sample data loaded — 20 papers, 6 chapters, 4 meetings, 4 deadlines.') }
  function clearAll() {
    if (!window.confirm('Clear all data? Papers, chapters, meetings and deadlines will be emptied.')) return
    setData({ papers: [], chapters: [], meetings: [], deadlines: [] })
    setNotice('All data cleared. Use “Load sample data” to restore the 20-paper sample set.')
  }

  const maxStatus = Math.max(1, ...STATUSES.map((s) => byStatus[s]))
  const maxTheme = Math.max(1, ...THEMES.map((t) => byTheme[t]))

  return (
    <div className="app">
      <header className="top">
        <h1>PhD Research Dashboard</h1>
        <p>Literature review &amp; thesis tracker — ML in healthcare. {data.papers.length} papers · {totals.actual.toLocaleString()} / {totals.target.toLocaleString()} words ({pct}%)</p>
        <div className="top-actions">
          <button onClick={() => downloadCsv(data.papers)}>Export papers (CSV)</button>
          <button onClick={loadSample}>Load sample data</button>
          <button onClick={clearAll}>Clear sample data</button>
          <button onClick={() => setTab('start')}>How to use in 5 minutes</button>
        </div>
        {notice && <p style={{ marginTop: 10 }} role="status">{notice}</p>}
      </header>

      <nav className="tabs" aria-label="Sections">
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? 'active' : ''} onClick={() => setTab(t.id)} aria-current={tab === t.id ? 'page' : undefined}>{t.label}</button>
        ))}
      </nav>

      {tab === 'dashboard' && (
        <>
          <div className="grid kpi">
            <div className="kpi-card"><div className="num">{data.papers.length}</div><div className="label">Total papers</div></div>
            <div className="kpi-card"><div className="num">{byStatus['Cited']}</div><div className="label">Cited</div></div>
            <div className="kpi-card"><div className="num">{byStatus['Read']}</div><div className="label">Read</div></div>
            <div className="kpi-card"><div className="num">{totals.actual.toLocaleString()}</div><div className="label">Words written</div></div>
            <div className="kpi-card"><div className="num">{totals.remaining.toLocaleString()}</div><div className="label">Words remaining</div></div>
            <div className="kpi-card">
              <div className="num">{nextDeadline ? Math.abs(daysUntil(nextDeadline.date)) : '—'}</div>
              <div className="label">{nextDeadline ? (daysUntil(nextDeadline.date) >= 0 ? `days to: ${nextDeadline.label}` : `days overdue: ${nextDeadline.label}`) : 'No deadlines'}</div>
            </div>
          </div>

          <div className="card" style={{ marginTop: 16 }}>
            <h2>Word-count progress</h2>
            <p>{totals.actual.toLocaleString()} of {totals.target.toLocaleString()} words · {totals.remaining.toLocaleString()} remaining · {pct}% complete</p>
            <div className="progress-track" role="progressbar" aria-valuenow={Math.round(totals.pct)} aria-valuemin={0} aria-valuemax={100}>
              <div className="progress-fill" style={{ width: `${Math.min(100, totals.pct)}%` }} />
            </div>
          </div>

          <div className="grid two">
            <div className="card">
              <h2>Papers by status</h2>
              {STATUSES.map((s) => (
                <div className="bar-row" key={s}>
                  <span>{s}</span>
                  <div className="bar-track"><div className="bar-fill" style={{ width: `${(byStatus[s] / maxStatus) * 100}%` }} /></div>
                  <strong>{byStatus[s]}</strong>
                </div>
              ))}
              <p className="muted">Total: {data.papers.length} papers (To Read {byStatus['To Read']} · Reading {byStatus['Reading']} · Read {byStatus['Read']} · Cited {byStatus['Cited']})</p>
            </div>
            <div className="card">
              <h2>Papers by theme</h2>
              {THEMES.map((t) => (
                <div className="bar-row" key={t}>
                  <span>{t}</span>
                  <div className="bar-track"><div className="bar-fill green" style={{ width: `${(byTheme[t] / maxTheme) * 100}%` }} /></div>
                  <strong>{byTheme[t]}</strong>
                </div>
              ))}
              <p className="muted">Diagnosis {byTheme['Diagnosis']} · Imaging {byTheme['Imaging']} · Clinical Prediction {byTheme['Clinical Prediction']} · Ethics &amp; Bias {byTheme['Ethics & Bias']} · Deployment {byTheme['Deployment']} · Other {byTheme['Other']}</p>
            </div>
          </div>

          <div className="card">
            <h2>Upcoming deadlines</h2>
            {sortedDeadlines.length === 0 ? <p className="muted">No deadlines yet.</p> : sortedDeadlines.slice(0, 4).map((d) => {
              const days = daysUntil(d.date)
              return (
                <div className="deadline" key={d.id}>
                  <span>{d.label} — {formatDate(d.date)}</span>
                  <span className={days < 0 ? 'overdue' : days <= 30 ? 'soon' : 'ok'}>{days < 0 ? `${Math.abs(days)} days overdue` : days === 0 ? 'Due today' : `${days} days left`}</span>
                </div>
              )
            })}
            <p><button className="btn small" onClick={() => setTab('supervisor')}>See all deadlines &amp; supervisor log →</button></p>
          </div>
        </>
      )}

      {tab === 'tracker' && (
        <div className="card">
          <h2>Literature Tracker</h2>
          <p className="muted">{filtered.length} of {data.papers.length} papers shown. Search by title or author; filter by status and theme.</p>
          <div className="toolbar">
            <input type="search" placeholder="Search title or author…" value={search} onChange={(e) => setSearch(e.target.value)} aria-label="Search papers" />
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value as 'All' | PaperStatus)} aria-label="Filter by status">
              <option value="All">All statuses</option>
              {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
            <select value={themeFilter} onChange={(e) => setThemeFilter(e.target.value as 'All' | Theme)} aria-label="Filter by theme">
              <option value="All">All themes</option>
              {THEMES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
            <button className="btn primary" onClick={startAdd}>+ Add paper</button>
            <button className="btn" onClick={() => downloadCsv(filtered)}>Export shown (CSV)</button>
          </div>

          {showForm && (
            <form onSubmit={savePaper} className="card" style={{ background: '#f8fafc' }}>
              <h3>{editingId ? 'Edit paper' : 'Add paper'}</h3>
              <div className="form-grid">
                <label>Author<input required value={form.author} onChange={(e) => setForm({ ...form, author: e.target.value })} placeholder="e.g. Smith et al." /></label>
                <label>Year<input type="number" value={form.year} onChange={(e) => setForm({ ...form, year: Number(e.target.value) })} /></label>
                <label>Journal<input value={form.journal} onChange={(e) => setForm({ ...form, journal: e.target.value })} /></label>
                <label>Theme<select value={form.theme} onChange={(e) => setForm({ ...form, theme: e.target.value as Theme })}>{THEMES.map((t) => <option key={t} value={t}>{t}</option>)}</select></label>
                <label>Method<input value={form.method} onChange={(e) => setForm({ ...form, method: e.target.value })} /></label>
                <label>Relevance<select value={form.relevance} onChange={(e) => setForm({ ...form, relevance: e.target.value as 'High' | 'Medium' | 'Low' })}><option>High</option><option>Medium</option><option>Low</option></select></label>
                <label>Status<select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value as PaperStatus })}>{STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}</select></label>
                <label className="full">Title<input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
                <label className="full">Key finding<textarea rows={2} value={form.keyFinding} onChange={(e) => setForm({ ...form, keyFinding: e.target.value })} /></label>
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
                <button className="btn primary" type="submit">{editingId ? 'Save changes' : 'Add paper'}</button>
                <button className="btn" type="button" onClick={() => { setShowForm(false); setEditingId(null) }}>Cancel</button>
              </div>
            </form>
          )}

          <div className="table-wrap">
            <table>
              <thead><tr><th>Author</th><th>Year</th><th>Title</th><th>Journal</th><th>Theme</th><th>Method</th><th>Key finding</th><th>Relevance</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>
                {filtered.map((p) => (
                  <tr key={p.id}>
                    <td>{p.author}</td><td>{p.year}</td><td><strong>{p.title}</strong></td><td>{p.journal}</td><td>{p.theme}</td><td>{p.method}</td><td>{p.keyFinding}</td><td>{p.relevance}</td>
                    <td><span className={statusClass(p.status)}>{p.status}</span></td>
                    <td style={{ whiteSpace: 'nowrap' }}>
                      <button className="btn small" onClick={() => startEdit(p)}>Edit</button>{' '}
                      <button className="btn small danger" onClick={() => deletePaper(p.id)}>Delete</button>
                    </td>
                  </tr>
                ))}
                {filtered.length === 0 && <tr><td colSpan={10} className="muted">No papers match. Clear the search/filters or add a paper.</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'synthesis' && (
        <div className="card">
          <h2>Synthesis Matrix</h2>
          <p className="muted">What the papers agree on, where they conflict, the key gap, and what it means for the thesis — grouped by theme, derived from the 20 sample papers.</p>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Theme</th><th>What agrees</th><th>What conflicts</th><th>Key gap</th><th>Implication</th></tr></thead>
              <tbody>
                {SYNTHESIS_MATRIX.map((r) => (
                  <tr key={r.theme}><td><strong>{r.theme}</strong></td><td>{r.agrees}</td><td>{r.conflicts}</td><td>{r.gap}</td><td>{r.implication}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="muted">Tip: when you add or reclassify papers in the tracker, revisit this matrix — a theme with only “To Read” papers is a claim you cannot yet defend.</p>
        </div>
      )}

      {tab === 'gaps' && (
        <>
          <div className="card"><h2>Gap Analysis</h2><p className="muted">Six gaps the literature leaves open. Each is a candidate contribution for the thesis — the strongest thesis claims sit where several themes point at the same gap.</p></div>
          <div className="grid two">
            {GAPS.map((g) => (
              <div className="card" key={g.id}>
                <h3>{g.id}. {g.title}</h3>
                <p>{g.detail}</p>
                <p className="muted">Linked themes: {g.linkedThemes}</p>
              </div>
            ))}
          </div>
        </>
      )}

      {tab === 'chapters' && (
        <div className="card">
          <h2>Chapter Tracker</h2>
          <p className="muted">Edit the “Actual” word count for any chapter — totals update immediately and are saved automatically.</p>
          <div className="chapter-row" style={{ fontWeight: 700 }}><span>Chapter</span><span>Target</span><span>Actual (editable)</span><span className="hide-m">Progress</span></div>
          {data.chapters.map((c: Chapter) => (
            <div className="chapter-row" key={c.id}>
              <span><strong>{c.name}</strong></span>
              <span>{c.target.toLocaleString()}</span>
              <span><input type="number" min={0} value={c.actual} onChange={(e) => updateChapter(c.id, Number(e.target.value))} aria-label={`${c.name} actual words`} /></span>
              <span className="hide-m">{c.target > 0 ? Math.round((c.actual / c.target) * 100) : 0}%</span>
            </div>
          ))}
          {data.chapters.length === 0 && <p className="muted">No chapters. Load sample data to restore the 6-chapter plan.</p>}
          <div style={{ marginTop: 16 }}>
            <p><strong>Totals: {totals.target.toLocaleString()} target / {totals.actual.toLocaleString()} actual / {totals.remaining.toLocaleString()} remaining — {pct}%</strong></p>
            <div className="progress-track"><div className="progress-fill" style={{ width: `${Math.min(100, totals.pct)}%` }} /></div>
          </div>
        </div>
      )}

      {tab === 'supervisor' && (
        <div className="grid two">
          <div className="card">
            <h2>Supervisor Log</h2>
            {data.meetings.length === 0 ? <p className="muted">No meetings logged.</p> : [...data.meetings].sort((a, b) => b.date.localeCompare(a.date)).map((m: Meeting) => (
              <div className="deadline" key={m.id}><span><strong>{formatDate(m.date)}</strong> — {m.note}</span></div>
            ))}
            <p className="muted">Sample meetings: 2026-01-20 scope agreed; 2026-02-10 synthesis matrix review, add bias/ethics theme; 2026-02-28 Chapter 2 outline approved; 2026-03-10 methodology feedback.</p>
          </div>
          <div className="card">
            <h2>Deadlines</h2>
            <p className="muted">Days left are computed from today ({new Date().toLocaleDateString()}).</p>
            {sortedDeadlines.length === 0 ? <p className="muted">No deadlines.</p> : sortedDeadlines.map((d: Deadline) => {
              const days = daysUntil(d.date)
              return (
                <div className="deadline" key={d.id}>
                  <span>{d.label} — {formatDate(d.date)}</span>
                  <span className={days < 0 ? 'overdue' : days <= 30 ? 'soon' : 'ok'}>{days < 0 ? `${Math.abs(days)} days overdue` : days === 0 ? 'Due today' : `${days} days left`}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {tab === 'start' && (
        <div className="card">
          <h2>Start Here — How to use this dashboard in 5 minutes</h2>
          <ol className="steps">
            <li><strong>Minute 1 — Dashboard:</strong> check the headline numbers: 20 papers, status and theme breakdowns, and word-count progress (10,200 of 29,500 words, 34.6%). The next deadline and its days-left count are at the top.</li>
            <li><strong>Minute 2 — Literature Tracker:</strong> search by title or author, filter by status or theme, and move a paper from To Read → Reading → Read → Cited as you work. Add a new paper with “+ Add paper”, edit or delete any row.</li>
            <li><strong>Minute 3 — Synthesis Matrix &amp; Gap Analysis:</strong> read what agrees and conflicts per theme, then pick one of the 6 gaps as your contribution. The matrix is derived from the 20 sample papers.</li>
            <li><strong>Minute 4 — Chapter Tracker:</strong> update the actual word count for the chapter you worked on today. Totals (29,500 target / 10,200 actual / 19,300 remaining) update instantly.</li>
            <li><strong>Minute 5 — Supervisor Log &amp; Deadlines:</strong> check the 4 sample meetings and 4 deadlines, note what is overdue, and export the paper list as CSV before your next meeting.</li>
          </ol>
          <h3>Your data stays yours</h3>
          <ul className="clean">
            <li>Everything is saved automatically to your browser’s localStorage and survives reload — no account, no server.</li>
            <li><strong>Load sample data</strong> restores the 20-paper sample set, 6 chapters, 4 meetings and 4 deadlines.</li>
            <li><strong>Clear sample data</strong> empties everything so you can start from a blank tracker with your own papers.</li>
            <li><strong>Export papers (CSV)</strong> downloads the paper list for Excel, Sheets, or your supervisor.</li>
          </ul>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button className="btn primary" onClick={() => setTab('tracker')}>Go to Literature Tracker →</button>
            <button className="btn" onClick={() => downloadCsv(data.papers)}>Export papers (CSV)</button>
          </div>
        </div>
      )}

      <footer>PhD Research Dashboard · Data saved locally in your browser (localStorage) · Sample data: 20 papers on ML in healthcare, 2016–2021.</footer>
    </div>
  )
}
