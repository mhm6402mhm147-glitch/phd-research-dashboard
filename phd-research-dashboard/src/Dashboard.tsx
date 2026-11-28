import {
  ArrowDownRight, ArrowRight, BookOpen, CalendarDays, CheckCheck, FileText,
} from 'lucide-react'
import type { Translate } from './locale'
import {
  dateLabel, daysUntil, STATUSES, THEMES, thesisTotals, type Workspace,
} from './model'

export const statusColors = ['#b9bfdf', '#8c7bd3', '#6050ad', '#548572']
export const number = (value: number) => value.toLocaleString('en-US')
export const statusClass = (status: string) => status.toLowerCase().replaceAll(' ', '-')

export function Progress({ value, label }: { value: number; label: string }) {
  return <div className="progress" role="progressbar" aria-label={label}
    aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.min(100, value)}>
    <span style={{ width: `${Math.min(100, value)}%` }} />
  </div>
}

export default function Dashboard({ data, today, open, t, language }: {
  data: Workspace
  today: string
  open: (page: 'literature' | 'chapters' | 'deadlines') => void
  t: Translate
  language: string
}) {
  const counts = STATUSES.map(status => data.papers.filter(paper => paper.status === status).length)
  const themes = [...new Set([...THEMES, ...data.papers.map(paper => paper.theme)])]
    .map(theme => ({ theme, count: data.papers.filter(paper => paper.theme === theme).length }))
  const maxTheme = Math.max(5, ...themes.map(row => row.count))
  const deadline = [...data.deadlines].filter(row => !row.done && row.date >= today)
    .sort((a, b) => a.date.localeCompare(b.date))[0]
  const overdue = data.deadlines.filter(row => !row.done && row.date < today).length
  const days = deadline ? daysUntil(deadline.date, today) : null
  const { target, actual, remaining, percent } = thesisTotals(data.chapters)
  let offset = 0
  const segments = counts.flatMap((count, index) => {
    if (!count) return []
    const start = offset
    offset += count / data.papers.length * 100
    return [`${statusColors[index]} ${start}% ${offset}%`]
  })

  const stats = [
    { label: 'Papers tracked', icon: BookOpen, value: data.papers.length, note: `Across ${themes.filter(row => row.count).length} research themes`, color: 'lavender' },
    { label: 'Read or cited', icon: CheckCheck, value: counts[2] + counts[3], note: `${counts[3]} already cited`, color: 'mint' },
    { label: 'Words written', icon: FileText, value: actual, note: `${percent.toFixed(1)}% of ${number(target)} target words`, color: 'lavender' },
    { label: 'Next deadline', icon: CalendarDays, value: days === null ? '—' : days === 0 ? t("Today") : `${days} ${days === 1 ? 'day' : 'days'}`, note: deadline?.title ?? (overdue ? `${overdue} overdue` : 'No upcoming deadlines'), color: 'amber' },
  ]

  return <>
    <div className="stat-grid">
      {stats.map(({ label, icon: Icon, value, note, color }) => (
        <section className="card stat" key={label}>
          <div className={'metric-icon ' + color}><Icon size={18} /></div>
          <div className="stat-label">{t(label)}</div>
          <strong>{typeof value === 'number' ? number(value) : value}</strong>
          <div className="stat-note">{note}</div>
        </section>
      ))}
    </div>
    <div className="chart-grid">
      <section className="card panel">
        <h2>{t("Reading status")}</h2>
        <p className="subtitle">Your literature review pipeline</p>
        <div className="donut-layout">
          <div className="donut" aria-hidden="true" style={{ background: segments.length ? `conic-gradient(${segments.join(',')})` : '#ebeaf2' }}>
            <div><strong>{data.papers.length}</strong><span>total papers</span></div>
          </div>
          <ul className="legend">
            {STATUSES.map((status, index) => <li key={status}>
              <i style={{ backgroundColor: statusColors[index] }} /><span>{t(status)}</span><b>{counts[index]}</b>
            </li>)}
          </ul>
        </div>
      </section>
      <section className="card panel">
        <h2>{t("Papers by theme")}</h2>
        <p className="subtitle">Coverage across your research areas</p>
        <div className="theme-chart">
          {themes.map(({ theme, count }, index) => <div className="theme-row" key={theme}>
            <span>{theme}</span>
            <div className="theme-track" aria-hidden="true"><div style={{ width: `${count / maxTheme * 100}%`, background: ['#7764c0', '#6450ae', '#8a79cc', '#a399d7', '#7967bd'][index % 5] }} /></div>
            <b>{count}</b>
          </div>)}
        </div>
      </section>
    </div>
    <div className="chart-grid lower-grid">
      <section className="card panel">
        <div className="panel-heading"><div><h2>{t("Thesis progress")}</h2><p className="subtitle">Word count across your chapters</p></div><button className="text-button" onClick={() => open('chapters')}>{t("Chapters")} <ArrowRight size={15} /></button></div>
        <div className="thesis-summary"><span><strong>{number(actual)}</strong> / {number(target)} words</span><b>{percent.toFixed(1)}%</b></div>
        <Progress value={percent} label="Overall thesis progress" />
        <p className="remaining"><ArrowDownRight size={15} /> {number(remaining)} words remaining</p>
      </section>
      <section className="card panel">
        <div className="panel-heading"><div><h2>{t("Upcoming deadlines")}</h2><p className="subtitle">Upcoming thesis milestones</p></div><button className="text-button" onClick={() => open('deadlines')}>{t("View all")} <ArrowRight size={15} /></button></div>
        <div className="deadline-preview">
          {[...data.deadlines].filter(row => !row.done && row.date >= today).sort((a, b) => a.date.localeCompare(b.date)).slice(0, 3).map(row => (
            <div key={row.id}><span className="deadline-icon"><CalendarDays size={16} /></span><strong>{row.title}</strong><time dateTime={row.date}>{dateLabel(row.date, language)}</time></div>
          ))}
          {!deadline && <p className="subtitle">No upcoming deadlines.</p>}
          {overdue > 0 && <p className="overdue">{overdue} overdue {overdue === 1 ? 'deadline' : 'deadlines'}</p>}
        </div>
      </section>
    </div>
  </>
}
