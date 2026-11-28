import { daysUntil, type Deadline, type Workspace } from './model'

const records = [
  ['due-1', 'Literature review draft', '2026-03-15', '2027-03-15', 12],
  ['due-2', 'Methodology outline', '2026-05-01', '2027-05-01', 26],
  ['due-3', 'Supervisory progress review', '2026-09-30', '2027-09-30', 41],
  ['due-4', 'Final thesis submission', '2026-12-15', '2027-12-15', null],
] as const
export const SAMPLE_DEADLINE_REVISION = 2027

export function sampleDeadlines(): Deadline[] {
  return records.map(([id, title, , date]) => ({ id, title, date, done: false }))
}

export function upgradeSampleDeadlines(data: Workspace): Workspace {
  if (data.sampleDeadlineRevision === SAMPLE_DEADLINE_REVISION) return data

  const meeting = data.meetings.find(row => row.id === 'meeting-1' && row.supervisor === 'Sample supervisor')
  const firstThree = records.slice(0, 3)
  const candidates = firstThree.map(([id, title]) =>
    data.deadlines.find(row => row.id === id && row.title === title),
  )
  const firstDates = candidates.map(row => row?.date ?? '')
  const originalRelativeGroup = daysUntil(firstDates[1], firstDates[0]) === 14
    && daysUntil(firstDates[2], firstDates[0]) === 29
  let matchedFirstThree = 0

  const deadlines = data.deadlines.map(row => {
    const index = records.findIndex(([id, title]) => row.id === id && (id === 'due-4' || row.title === title))
    if (index < 0) return row
    const [, , oldDate, newDate, relativeDays] = records[index]
    const originalRelativeDate = relativeDays !== null && (
      originalRelativeGroup || (meeting && daysUntil(row.date, meeting.date) === relativeDays + 4)
    )
    if (row.date !== oldDate && row.date !== newDate && !originalRelativeDate) return row
    if (index < 3) matchedFirstThree += 1
    return row.date === newDate ? row : { ...row, date: newDate }
  })

  if (matchedFirstThree === 3 && !deadlines.some(row => row.id === 'due-4')) {
    deadlines.push(sampleDeadlines()[3])
  }
  return { ...data, deadlines, sampleDeadlineRevision: SAMPLE_DEADLINE_REVISION }
}
