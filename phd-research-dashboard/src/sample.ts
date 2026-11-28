import { localDate, type Paper, type Status, type Workspace, THEMES } from './model'

import { sampleDeadlines, SAMPLE_DEADLINE_REVISION } from './sampleDeadlines'

type SamplePaper = [
  author: string, year: number, title: string, journal: string,
  method: string, finding: string, relevance: string, status: Status,
]

// Fictional records for trying the dashboard. Replace them with verified citations.
const samples: SamplePaper[][] = [
  [
    ['Chen et al.', 2024, 'Early detection of sepsis with machine learning', 'Journal of Clinical AI', 'Gradient boosting', 'Vitals improved early classification in a retrospective cohort.', 'Compare clinical input variables.', 'Cited'],
    ['Reed et al.', 2023, 'Predicting diabetic retinopathy from primary-care records', 'Digital Diagnosis Review', 'Random forest', 'Adding lab measurements improved sensitivity.', 'Compare low-cost screening inputs.', 'Read'],
    ['Nair et al.', 2025, 'Machine learning for rare disease triage', 'Computational Medicine Review', 'Case-control study', 'Class imbalance affected diagnostic performance.', 'Discuss rare outcome evaluation.', 'Reading'],
    ['Hassan et al.', 2024, 'Multimodal diagnostic support in emergency care', 'Emergency Informatics Review', 'Multimodal classifier', 'Combining structured and narrative inputs improved discrimination.', 'Review multimodal feature design.', 'To Read'],
  ],
  [
    ['Patel et al.', 2025, 'Deep learning for chest X-ray triage', 'Imaging Analytics Review', 'Convolutional network', 'Site-specific calibration improved classification.', 'Compare imaging validation methods.', 'Read'],
    ['Flores et al.', 2023, 'Cross-site MRI segmentation with transfer learning', 'Journal of Imaging Methods', 'Transfer learning', 'Fine-tuning improved performance on new scanners.', 'Use for domain shift discussion.', 'Cited'],
    ['Ahmed et al.', 2024, 'Weakly supervised detection in digital pathology', 'Clinical Imaging Methods', 'Multiple-instance learning', 'Slide-level labels supported detection of larger lesions.', 'Compare annotation strategies.', 'Reading'],
    ['Park et al.', 2025, 'Ultrasound classification across devices', 'Imaging Analytics Review', 'External validation', 'Performance varied across probe types.', 'Review device-dependent generalizability.', 'Read'],
    ['Davis et al.', 2022, 'Self-supervised learning for CT interpretation', 'Computational Imaging Review', 'Contrastive pretraining', 'Pretraining reduced demand for labeled scans.', 'Compare data-efficient workflows.', 'To Read'],
  ],
  [
    ['Nguyen et al.', 2024, 'Predicting hospital readmission from EHR data', 'Clinical Informatics Reports', 'Temporal validation', 'A chronological split produced lower estimates than random splits.', 'Compare evaluation protocols.', 'Cited'],
    ['Okafor et al.', 2024, 'Short-term deterioration risk on general wards', 'Journal of Clinical AI', 'Survival analysis', 'Recent vital-sign changes contributed to risk estimates.', 'Compare time-to-event approaches.', 'Read'],
    ['Rossi et al.', 2023, 'Calibrating 30-day mortality risk models', 'Clinical Prediction Review', 'Calibration study', 'Local recalibration reduced probability error.', 'Use for model calibration discussion.', 'Reading'],
    ['Wong et al.', 2025, 'Predicting medication-related adverse events', 'Digital Diagnosis Review', 'Sequence modeling', 'Independent validation showed lower precision.', 'Examine predictive performance under shift.', 'Read'],
  ],
  [
    ['Johnson et al.', 2023, 'Auditing bias in clinical risk scores', 'Responsible Health AI Review', 'Subgroup audit', 'False-negative rates differed across subgroups.', 'Compare fairness metrics.', 'Read'],
    ['Khan et al.', 2025, 'Consent and transparency in hospital AI', 'Responsible Health AI Review', 'Qualitative interviews', 'Participants requested clearer explanations of model use.', 'Ground the ethics discussion.', 'Reading'],
    ['Lewis et al.', 2024, 'Missing data and fairness in clinical ML', 'Health Data Methods', 'Sensitivity analysis', 'Missingness patterns changed subgroup estimates.', 'Inform the gap on subgroup calibration.', 'To Read'],
  ],
  [
    ['Martinez et al.', 2025, 'Silent deployment of an inpatient warning model', 'Applied Health AI Reports', 'Prospective silent trial', 'Alarm burden varied between wards.', 'Compare silent deployment methods.', 'Cited'],
    ['Ibrahim et al.', 2023, 'Monitoring data drift after hospital AI rollout', 'Clinical Informatics Reports', 'Longitudinal monitoring', 'Changes in coding patterns triggered drift alerts.', 'Discuss post-launch monitoring.', 'Read'],
    ['Shah et al.', 2024, 'Clinician responses to model-generated alerts', 'Applied Health AI Reports', 'Workflow observation', 'Alert timing influenced response rates.', 'Use for workflow integration discussion.', 'Reading'],
    ['Morgan et al.', 2025, 'Estimating operational costs of clinical AI', 'Healthcare Systems Review', 'Cost analysis', 'Ongoing integration dominated implementation costs.', 'Compare deployment resource demands.', 'To Read'],
  ],
]

export function sampleWorkspace(): Workspace {
  function offset(days: number) {
    const date = new Date()
    date.setDate(date.getDate() + days)
    return localDate(date)
  }

  const papers = samples.flatMap((group, index) =>
    group.map(([author, year, title, journal, method, finding, relevance, status], row): Paper => ({
      id: `paper-${index}-${row}`, author, year, title, journal,
      theme: THEMES[index], method, finding, relevance, status,
    })),
  )
  return {
    papers,
    chapters: [
      { id: 'intro', title: 'Introduction', target: 3000, actual: 2100 },
      { id: 'lit', title: 'Literature Review', target: 8000, actual: 5400 },
      { id: 'method', title: 'Methodology', target: 5000, actual: 1800 },
      { id: 'results', title: 'Results', target: 6000, actual: 900 },
      { id: 'discussion', title: 'Discussion', target: 5000, actual: 0 },
      { id: 'conclusion', title: 'Conclusion', target: 2500, actual: 0 },
    ],
    gaps: [
      { id: 'gap-1', title: 'Validation across hospitals', theme: 'Imaging', evidence: 'Several sample studies report variation across scanners or sites.', opportunity: 'Compare independent-site results and document any recalibration.', status: 'Investigating' },
      { id: 'gap-2', title: 'Subgroup calibration after launch', theme: 'Ethics & Bias', evidence: 'Subgroup differences are documented in predeployment evaluation.', opportunity: 'Track calibration across patient groups after rollout.', status: 'Open' },
    ],
    deadlines: sampleDeadlines(),
    sampleDeadlineRevision: SAMPLE_DEADLINE_REVISION,
    meetings: [
      { id: 'meeting-1', date: offset(-4), supervisor: 'Sample supervisor', notes: 'Discussed scope and external validation criteria.', actions: 'Group evidence by theme and flag studies with independent validation.' },
    ],
  }
}
