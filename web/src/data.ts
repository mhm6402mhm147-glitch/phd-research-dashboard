import type { Chapter, DashboardData, Deadline, Meeting, Paper } from './types'

export const SAMPLE_PAPERS: Paper[] = [
  { id: 'p01', author: 'McKinney et al.', year: 2020, title: 'International evaluation of an AI system for breast cancer screening', journal: 'Nature', theme: 'Imaging', method: 'CNN', keyFinding: 'Outperformed radiologists on screening mammograms', relevance: 'High', status: 'Reading' },
  { id: 'p02', author: 'Seyyed-Kalantari et al.', year: 2021, title: 'CheXclusion: Fairness gaps in deep chest radiograph classifiers', journal: 'Nature Machine Intelligence', theme: 'Imaging', method: 'CNN', keyFinding: 'Performance gaps across patient subgroups', relevance: 'High', status: 'Read' },
  { id: 'p03', author: 'Esteva et al.', year: 2017, title: 'Dermatologist-level classification of skin cancer with deep neural networks', journal: 'Nature', theme: 'Imaging', method: 'CNN', keyFinding: 'Matched dermatologists on skin lesions', relevance: 'High', status: 'Cited' },
  { id: 'p04', author: 'Rajpurkar et al.', year: 2017, title: 'CheXNet: Radiologist-level pneumonia detection on chest X-rays', journal: 'arXiv', theme: 'Imaging', method: 'CNN', keyFinding: 'Radiologist-level pneumonia detection', relevance: 'Medium', status: 'To Read' },
  { id: 'p05', author: 'Gulshan et al.', year: 2016, title: 'Development and validation of a deep learning algorithm for detection of diabetic retinopathy', journal: 'JAMA', theme: 'Imaging', method: 'CNN', keyFinding: 'High sensitivity for diabetic retinopathy', relevance: 'High', status: 'Read' },
  { id: 'p06', author: 'Nagendran et al.', year: 2020, title: 'Artificial intelligence versus clinicians: systematic review', journal: 'BMJ', theme: 'Diagnosis', method: 'Systematic review', keyFinding: 'AI matched clinicians in many diagnostic tasks, evidence quality varied', relevance: 'High', status: 'Read' },
  { id: 'p07', author: 'De Fauw et al.', year: 2018, title: 'Clinically applicable deep learning for diagnosis and referral in retinal disease', journal: 'Nature Medicine', theme: 'Diagnosis', method: 'Deep learning', keyFinding: 'Referral decisions matching experts', relevance: 'Medium', status: 'Reading' },
  { id: 'p08', author: 'Liu et al.', year: 2019, title: 'A comparison of deep learning performance against health-care professionals', journal: 'Lancet Digital Health', theme: 'Diagnosis', method: 'Meta-analysis', keyFinding: 'Deep learning comparable to clinicians', relevance: 'High', status: 'Cited' },
  { id: 'p09', author: 'Topol', year: 2019, title: 'High-performance medicine: the convergence of human and artificial intelligence', journal: 'Nature Medicine', theme: 'Diagnosis', method: 'Review', keyFinding: 'AI augments clinicians, not replaces', relevance: 'Medium', status: 'To Read' },
  { id: 'p10', author: 'Rajkomar et al.', year: 2018, title: 'Scalable and accurate deep learning with electronic health records', journal: 'npj Digital Medicine', theme: 'Clinical Prediction', method: 'Deep learning on EHR', keyFinding: 'Predicted mortality, readmission, length of stay', relevance: 'High', status: 'Cited' },
  { id: 'p11', author: 'Tomašev et al.', year: 2019, title: 'A clinically applicable approach to continuous prediction of future acute kidney injury', journal: 'Nature', theme: 'Clinical Prediction', method: 'RNN', keyFinding: 'Predicted AKI 48h ahead', relevance: 'High', status: 'Read' },
  { id: 'p12', author: 'Miotto et al.', year: 2016, title: 'Deep Patient: unsupervised representation to predict future of patients', journal: 'Scientific Reports', theme: 'Clinical Prediction', method: 'Deep learning', keyFinding: 'Improved disease prediction from EHR', relevance: 'Medium', status: 'Reading' },
  { id: 'p13', author: 'Shickel et al.', year: 2018, title: 'Deep learning for in-hospital mortality prediction', journal: 'Journal of Biomedical Informatics', theme: 'Clinical Prediction', method: 'RNN', keyFinding: 'Better mortality prediction than baselines', relevance: 'Medium', status: 'To Read' },
  { id: 'p14', author: 'Obermeyer et al.', year: 2019, title: 'Dissecting racial bias in an algorithm used to manage the health of populations', journal: 'Science', theme: 'Ethics & Bias', method: 'Algorithm audit', keyFinding: 'Racial bias in care allocation algorithm', relevance: 'High', status: 'Cited' },
  { id: 'p15', author: 'Char et al.', year: 2018, title: 'Implementing machine learning in health care — addressing ethical challenges', journal: 'NEJM', theme: 'Ethics & Bias', method: 'Ethics analysis', keyFinding: 'Framework for ethical ML deployment', relevance: 'High', status: 'Read' },
  { id: 'p16', author: 'Vayena et al.', year: 2018, title: 'Machine learning in medicine: addressing ethical challenges', journal: 'PLOS Medicine', theme: 'Ethics & Bias', method: 'Ethics review', keyFinding: 'Privacy, consent, accountability gaps', relevance: 'Medium', status: 'Reading' },
  { id: 'p17', author: 'Sendak et al.', year: 2020, title: 'A path for translation of machine learning products into healthcare delivery', journal: 'EMJ', theme: 'Deployment', method: 'Implementation study', keyFinding: 'Governance model for ML deployment', relevance: 'High', status: 'Read' },
  { id: 'p18', author: 'Wiens et al.', year: 2019, title: 'Do no harm: a roadmap for responsible machine learning for health care', journal: 'Nature Medicine', theme: 'Deployment', method: 'Roadmap', keyFinding: 'Checklist for safe deployment', relevance: 'Medium', status: 'Reading' },
  { id: 'p19', author: 'Kelly et al.', year: 2019, title: 'Key challenges for delivering clinical impact with artificial intelligence', journal: 'BMC Medicine', theme: 'Deployment', method: 'Review', keyFinding: 'Translation barriers: validation, workflow', relevance: 'Medium', status: 'To Read' },
  { id: 'p20', author: 'Challen et al.', year: 2019, title: 'Artificial intelligence, bias and clinical safety', journal: 'BMJ Quality & Safety', theme: 'Deployment', method: 'Safety analysis', keyFinding: 'Safety risks when models drift', relevance: 'Medium', status: 'Read' },
]

export const SAMPLE_CHAPTERS: Chapter[] = [
  { id: 'c1', name: 'Introduction', target: 3000, actual: 2100 },
  { id: 'c2', name: 'Literature Review', target: 8000, actual: 5400 },
  { id: 'c3', name: 'Methodology', target: 5000, actual: 1800 },
  { id: 'c4', name: 'Results', target: 6000, actual: 900 },
  { id: 'c5', name: 'Discussion', target: 5000, actual: 0 },
  { id: 'c6', name: 'Conclusion', target: 2500, actual: 0 },
]

export const SAMPLE_MEETINGS: Meeting[] = [
  { id: 'm1', date: '2026-01-20', note: 'Scope agreed' },
  { id: 'm2', date: '2026-02-10', note: 'Synthesis matrix review — add bias/ethics theme' },
  { id: 'm3', date: '2026-02-28', note: 'Chapter 2 outline approved' },
  { id: 'm4', date: '2026-03-10', note: 'Methodology feedback' },
]

export const SAMPLE_DEADLINES: Deadline[] = [
  { id: 'd1', date: '2026-03-15', label: 'Literature review draft' },
  { id: 'd2', date: '2026-05-01', label: 'Methodology draft' },
  { id: 'd3', date: '2026-09-30', label: 'Full thesis draft' },
  { id: 'd4', date: '2026-12-15', label: 'Final submission' },
]

export const SAMPLE_DATA: DashboardData = {
  papers: SAMPLE_PAPERS,
  chapters: SAMPLE_CHAPTERS,
  meetings: SAMPLE_MEETINGS,
  deadlines: SAMPLE_DEADLINES,
}

export interface SynthesisRow {
  theme: string
  agrees: string
  conflicts: string
  gap: string
  implication: string
}

/** Derived from the 20 sample papers above — no invented papers. */
export const SYNTHESIS_MATRIX: SynthesisRow[] = [
  {
    theme: 'Imaging',
    agrees: 'CNNs match or outperform clinicians on screening and detection tasks (McKinney, Esteva, Gulshan, Rajpurkar).',
    conflicts: 'High headline accuracy coexists with subgroup performance gaps (Seyyed-Kalantari) — accuracy alone does not prove equity.',
    gap: 'External validation across sites, scanners and populations is rarely reported.',
    implication: 'Cite imaging accuracy alongside fairness and validation limits; do not generalise single-site results.',
  },
  {
    theme: 'Diagnosis',
    agrees: 'AI is broadly comparable to clinicians on diagnostic tasks (Nagendran, Liu, De Fauw).',
    conflicts: 'Evidence quality varies widely (Nagendran) and most studies are retrospective, not prospective.',
    gap: 'Prospective, head-to-head evaluation in live clinical workflows is scarce.',
    implication: 'Frame diagnostic claims as conditional on study design and evidence quality.',
  },
  {
    theme: 'Clinical Prediction',
    agrees: 'EHR deep-learning models predict mortality, readmission and AKI ahead of events (Rajkomar, Tomašev, Miotto, Shickel).',
    conflicts: 'Gains over baselines are modest in some settings, and models are rarely tested after deployment.',
    gap: 'Longitudinal outcomes after deployment and handling of missing EHR data are under-studied.',
    implication: 'Prediction papers support feasibility, not proven patient benefit — keep that distinction in the review.',
  },
  {
    theme: 'Ethics & Bias',
    agrees: 'Bias, privacy, consent and accountability are recognised risks in every ethics paper (Obermeyer, Char, Vayena).',
    conflicts: 'Audits expose harm in deployed systems (Obermeyer) while frameworks (Char, Vayena) remain largely untested in practice.',
    gap: 'Fairness auditing in live deployment, with agreed metrics and accountability, is missing.',
    implication: 'Make fairness auditing a central evaluation criterion, not an afterthought.',
  },
  {
    theme: 'Deployment',
    agrees: 'Translation needs governance, safety checks and workflow fit, not just a good model (Sendak, Wiens, Kelly, Challen).',
    conflicts: 'Roadmaps and checklists exist (Wiens, Sendak) but adoption and drift monitoring in practice are rarely evidenced.',
    gap: 'Clinician-in-the-loop workflows and model-drift / safety monitoring after go-live are thinly evidenced.',
    implication: 'The thesis should evaluate deployment as a socio-technical process, including monitoring and human oversight.',
  },
]

export interface Gap {
  id: number
  title: string
  detail: string
  linkedThemes: string
}

export const GAPS: Gap[] = [
  { id: 1, title: 'External validation in low-resource settings', detail: 'Most high-performing models are validated on data from well-resourced sites. Performance in low-resource settings — different scanners, coding practices and patient mixes — is rarely tested.', linkedThemes: 'Imaging · Diagnosis' },
  { id: 2, title: 'Fairness auditing in deployment', detail: 'Subgroup performance is seldom audited once a model is live. There is no agreed, routinely applied audit standard for deployed clinical models.', linkedThemes: 'Ethics & Bias · Deployment' },
  { id: 3, title: 'Clinician-in-the-loop workflows', detail: 'Few studies design, test or evaluate how clinicians actually interact with model outputs — when they override, trust or ignore them — in real workflows.', linkedThemes: 'Diagnosis · Deployment' },
  { id: 4, title: 'Longitudinal outcomes after deployment', detail: 'Studies report short-term predictive accuracy, not whether deployment changes patient outcomes, workload or costs over months and years.', linkedThemes: 'Clinical Prediction · Deployment' },
  { id: 5, title: 'Explainability for high-stakes diagnosis', detail: 'For high-stakes decisions, clinicians need explanations they can act on. Current explainability methods are rarely evaluated for clinical usefulness.', linkedThemes: 'Diagnosis · Imaging' },
  { id: 6, title: 'Data quality / EHR missingness handling', detail: 'Missing, inconsistent and miscoded EHR data can bias predictions, yet missingness handling is often undocumented and its impact unmeasured.', linkedThemes: 'Clinical Prediction · Ethics & Bias' },
]

export function wordTotals(chapters: Chapter[]) {
  const target = chapters.reduce((s, c) => s + c.target, 0)
  const actual = chapters.reduce((s, c) => s + c.actual, 0)
  const remaining = Math.max(0, target - actual)
  const pct = target > 0 ? (actual / target) * 100 : 0
  return { target, actual, remaining, pct }
}

/** Whole days from today (local midnight) to a YYYY-MM-DD date. Negative = overdue. */
export function daysUntil(dateStr: string, today = new Date()): number {
  const [y, m, d] = dateStr.split('-').map(Number)
  const target = new Date(y, m - 1, d)
  const start = new Date(today.getFullYear(), today.getMonth(), today.getDate())
  return Math.round((target.getTime() - start.getTime()) / 86400000)
}

export function formatDate(dateStr: string): string {
  const [y, m, d] = dateStr.split('-').map(Number)
  return new Date(y, m - 1, d).toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function papersToCsv(papers: Paper[]): string {
  const esc = (v: string | number) => `"${String(v).replace(/"/g, '""')}"`
  const header = ['Author', 'Year', 'Title', 'Journal', 'Theme', 'Method', 'Key Finding', 'Relevance', 'Status']
  const rows = papers.map((p) => [p.author, p.year, p.title, p.journal, p.theme, p.method, p.keyFinding, p.relevance, p.status].map(esc).join(','))
  return [header.map(esc).join(','), ...rows].join('\n')
}
