export type PaperStatus = 'To Read' | 'Reading' | 'Read' | 'Cited'
export type Theme =
  | 'Diagnosis'
  | 'Imaging'
  | 'Clinical Prediction'
  | 'Ethics & Bias'
  | 'Deployment'
  | 'Other'

export interface Paper {
  id: string
  author: string
  year: number
  title: string
  journal: string
  theme: Theme
  method: string
  keyFinding: string
  relevance: 'High' | 'Medium' | 'Low'
  status: PaperStatus
}

export interface Chapter {
  id: string
  name: string
  target: number
  actual: number
}

export interface Meeting {
  id: string
  date: string // YYYY-MM-DD
  note: string
}

export interface Deadline {
  id: string
  date: string // YYYY-MM-DD
  label: string
}

export interface DashboardData {
  papers: Paper[]
  chapters: Chapter[]
  meetings: Meeting[]
  deadlines: Deadline[]
}

export const STATUSES: PaperStatus[] = ['To Read', 'Reading', 'Read', 'Cited']
export const THEMES: Theme[] = [
  'Diagnosis',
  'Imaging',
  'Clinical Prediction',
  'Ethics & Bias',
  'Deployment',
  'Other',
]
