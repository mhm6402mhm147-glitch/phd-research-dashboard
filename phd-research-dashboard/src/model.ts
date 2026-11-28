export const STATUSES = ['To Read', 'Reading', 'Read', 'Cited'] as const
export const THEMES = ['Diagnosis', 'Imaging', 'Clinical Prediction', 'Ethics & Bias', 'Deployment'] as const
export type Status = (typeof STATUSES)[number]

export interface Paper {
  id: string
  author: string
  year: number
  title: string
  journal: string
  theme: string
  method: string
  finding: string
  relevance: string
  status: Status
}

export interface Chapter {
  id: string
  title: string
  target: number
  actual: number
}

export interface Gap {
  id: string
  title: string
  theme: string
  evidence: string
  opportunity: string
  status: string
}

export interface Deadline {
  id: string
  title: string
  date: string
  done: boolean
}

export interface Meeting {
  id: string
  date: string
  supervisor: string
  notes: string
  actions: string
}

export interface Workspace {
  papers: Paper[]
  chapters: Chapter[]
  gaps: Gap[]
  deadlines: Deadline[]
  meetings: Meeting[]
  sampleDeadlineRevision?: number
}

export const STORAGE_KEY = 'phd-research-dashboard:v1'

export function localDate(date = new Date()) {
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${date.getFullYear()}-${month}-${day}`
}

export function dateLabel(date: string, language = 'en-US') {
  return new Date(date + 'T12:00:00').toLocaleDateString(language, {
    month: 'short', day: 'numeric', year: 'numeric',
  })
}

export function daysUntil(date: string, today = localDate()) {
  return Math.round((Date.parse(date) - Date.parse(today)) / 86_400_000)
}

export function thesisTotals(chapters: Chapter[]) {
  const target = chapters.reduce((sum, chapter) => sum + chapter.target, 0)
  const actual = chapters.reduce((sum, chapter) => sum + chapter.actual, 0)
  return {
    target, actual,
    remaining: Math.max(0, target - actual),
    percent: target ? (actual / target) * 100 : 0,
  }
}

export function put<T extends { id: string }>(records: T[], record: T) {
  return records.some(row => row.id === record.id)
    ? records.map(row => row.id === record.id ? record : row)
    : [...records, record]
}

export function csvText(rows: (string | number | boolean)[][]) {
  return '\uFEFF' + rows.map(row => row.map(value => {
    // Keep user-entered text from being executed as a spreadsheet formula.
    const input = String(value)
    const escaped = typeof value === 'string' && /^(?:\s*[=+@-]|[\t\r\n])/.test(input)
      ? "'" + input : input
    return '"' + escaped.replaceAll('"', '""') + '"'
  }).join(',')).join('\r\n') + '\r\n'
}

export function downloadCsv(name: string, rows: (string | number | boolean)[][]) {
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([csvText(rows)], { type: 'text/csv;charset=utf-8' }))
  link.download = name + '.csv'
  document.body.append(link)
  link.click()
  link.remove()
  window.setTimeout(() => URL.revokeObjectURL(link.href), 1000)
}
