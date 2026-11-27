"""Sample data + JSON persistence for the PhD Research Dashboard (Flet app).

The canonical 20-paper sample set lives here. ``data.json`` (created next to
this file on first run) is the live store: every edit in the app is saved
there, so the data survives a restart. ``load_sample_data()`` returns a fresh
deep copy of the canonical sample data.
"""

from __future__ import annotations

import copy
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
CSV_FILE = os.path.join(BASE_DIR, "papers.csv")

STATUSES = ["To Read", "Reading", "Read", "Cited"]
THEMES = [
    "Diagnosis",
    "Imaging",
    "Clinical Prediction",
    "Ethics & Bias",
    "Deployment",
    "Other",
]

# ---------------------------------------------------------------------------
# Canonical 20-paper sample data — do not change these papers.
# ---------------------------------------------------------------------------
SAMPLE_PAPERS = [
    {
        "id": 1,
        "authors": "McKinney et al.",
        "year": 2020,
        "title": "International evaluation of an AI system for breast cancer screening",
        "journal": "Nature",
        "theme": "Imaging",
        "method": "CNN",
        "finding": "Outperformed radiologists on screening mammograms",
        "relevance": "High",
        "status": "Reading",
    },
    {
        "id": 2,
        "authors": "Seyyed-Kalantari et al.",
        "year": 2021,
        "title": "CheXclusion: Fairness gaps in deep chest radiograph classifiers",
        "journal": "Nature Machine Intelligence",
        "theme": "Imaging",
        "method": "CNN",
        "finding": "Performance gaps across patient subgroups",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 3,
        "authors": "Esteva et al.",
        "year": 2017,
        "title": "Dermatologist-level classification of skin cancer with deep neural networks",
        "journal": "Nature",
        "theme": "Imaging",
        "method": "CNN",
        "finding": "Matched dermatologists on skin lesions",
        "relevance": "High",
        "status": "Cited",
    },
    {
        "id": 4,
        "authors": "Rajpurkar et al.",
        "year": 2017,
        "title": "CheXNet: Radiologist-level pneumonia detection on chest X-rays",
        "journal": "arXiv",
        "theme": "Imaging",
        "method": "CNN",
        "finding": "Radiologist-level pneumonia detection",
        "relevance": "Medium",
        "status": "To Read",
    },
    {
        "id": 5,
        "authors": "Gulshan et al.",
        "year": 2016,
        "title": "Development and validation of a deep learning algorithm for detection of diabetic retinopathy",
        "journal": "JAMA",
        "theme": "Imaging",
        "method": "CNN",
        "finding": "High sensitivity for diabetic retinopathy",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 6,
        "authors": "Nagendran et al.",
        "year": 2020,
        "title": "Artificial intelligence versus clinicians: systematic review",
        "journal": "BMJ",
        "theme": "Diagnosis",
        "method": "Systematic review",
        "finding": "AI matched clinicians in many diagnostic tasks, evidence quality varied",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 7,
        "authors": "De Fauw et al.",
        "year": 2018,
        "title": "Clinically applicable deep learning for diagnosis and referral in retinal disease",
        "journal": "Nature Medicine",
        "theme": "Diagnosis",
        "method": "Deep learning",
        "finding": "Referral decisions matching experts",
        "relevance": "Medium",
        "status": "Reading",
    },
    {
        "id": 8,
        "authors": "Liu et al.",
        "year": 2019,
        "title": "A comparison of deep learning performance against health-care professionals",
        "journal": "Lancet Digital Health",
        "theme": "Diagnosis",
        "method": "Meta-analysis",
        "finding": "Deep learning comparable to clinicians",
        "relevance": "High",
        "status": "Cited",
    },
    {
        "id": 9,
        "authors": "Topol",
        "year": 2019,
        "title": "High-performance medicine: the convergence of human and artificial intelligence",
        "journal": "Nature Medicine",
        "theme": "Diagnosis",
        "method": "Review",
        "finding": "AI augments clinicians, not replaces",
        "relevance": "Medium",
        "status": "To Read",
    },
    {
        "id": 10,
        "authors": "Rajkomar et al.",
        "year": 2018,
        "title": "Scalable and accurate deep learning with electronic health records",
        "journal": "npj Digital Medicine",
        "theme": "Clinical Prediction",
        "method": "Deep learning on EHR",
        "finding": "Predicted mortality, readmission, length of stay",
        "relevance": "High",
        "status": "Cited",
    },
    {
        "id": 11,
        "authors": "Tomašev et al.",
        "year": 2019,
        "title": "A clinically applicable approach to continuous prediction of future acute kidney injury",
        "journal": "Nature",
        "theme": "Clinical Prediction",
        "method": "RNN",
        "finding": "Predicted AKI 48h ahead",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 12,
        "authors": "Miotto et al.",
        "year": 2016,
        "title": "Deep Patient: unsupervised representation to predict future of patients",
        "journal": "Scientific Reports",
        "theme": "Clinical Prediction",
        "method": "Deep learning",
        "finding": "Improved disease prediction from EHR",
        "relevance": "Medium",
        "status": "Reading",
    },
    {
        "id": 13,
        "authors": "Shickel et al.",
        "year": 2018,
        "title": "Deep learning for in-hospital mortality prediction",
        "journal": "Journal of Biomedical Informatics",
        "theme": "Clinical Prediction",
        "method": "RNN",
        "finding": "Better mortality prediction than baselines",
        "relevance": "Medium",
        "status": "To Read",
    },
    {
        "id": 14,
        "authors": "Obermeyer et al.",
        "year": 2019,
        "title": "Dissecting racial bias in an algorithm used to manage the health of populations",
        "journal": "Science",
        "theme": "Ethics & Bias",
        "method": "Algorithm audit",
        "finding": "Racial bias in care allocation algorithm",
        "relevance": "High",
        "status": "Cited",
    },
    {
        "id": 15,
        "authors": "Char et al.",
        "year": 2018,
        "title": "Implementing machine learning in health care — addressing ethical challenges",
        "journal": "NEJM",
        "theme": "Ethics & Bias",
        "method": "Ethics analysis",
        "finding": "Framework for ethical ML deployment",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 16,
        "authors": "Vayena et al.",
        "year": 2018,
        "title": "Machine learning in medicine: addressing ethical challenges",
        "journal": "PLOS Medicine",
        "theme": "Ethics & Bias",
        "method": "Ethics review",
        "finding": "Privacy, consent, accountability gaps",
        "relevance": "Medium",
        "status": "Reading",
    },
    {
        "id": 17,
        "authors": "Sendak et al.",
        "year": 2020,
        "title": "A path for translation of machine learning products into healthcare delivery",
        "journal": "EMJ",
        "theme": "Deployment",
        "method": "Implementation study",
        "finding": "Governance model for ML deployment",
        "relevance": "High",
        "status": "Read",
    },
    {
        "id": 18,
        "authors": "Wiens et al.",
        "year": 2019,
        "title": "Do no harm: a roadmap for responsible machine learning for health care",
        "journal": "Nature Medicine",
        "theme": "Deployment",
        "method": "Roadmap",
        "finding": "Checklist for safe deployment",
        "relevance": "Medium",
        "status": "Reading",
    },
    {
        "id": 19,
        "authors": "Kelly et al.",
        "year": 2019,
        "title": "Key challenges for delivering clinical impact with artificial intelligence",
        "journal": "BMC Medicine",
        "theme": "Deployment",
        "method": "Review",
        "finding": "Translation barriers: validation, workflow",
        "relevance": "Medium",
        "status": "To Read",
    },
    {
        "id": 20,
        "authors": "Challen et al.",
        "year": 2019,
        "title": "Artificial intelligence, bias and clinical safety",
        "journal": "BMJ Quality & Safety",
        "theme": "Deployment",
        "method": "Safety analysis",
        "finding": "Safety risks when models drift",
        "relevance": "Medium",
        "status": "Read",
    },
]

SAMPLE_CHAPTERS = [
    {"name": "Introduction", "target": 3000, "actual": 2100},
    {"name": "Literature Review", "target": 8000, "actual": 5400},
    {"name": "Methodology", "target": 5000, "actual": 1800},
    {"name": "Results", "target": 6000, "actual": 900},
    {"name": "Discussion", "target": 5000, "actual": 0},
    {"name": "Conclusion", "target": 2500, "actual": 0},
]

SAMPLE_MEETINGS = [
    {
        "date": "2026-01-20",
        "title": "Scope agreed",
        "notes": "Thesis scope and research questions agreed with supervisor.",
    },
    {
        "date": "2026-02-10",
        "title": "Synthesis matrix review",
        "notes": "Reviewed the synthesis matrix; supervisor asked to add a bias/ethics theme.",
    },
    {
        "date": "2026-02-28",
        "title": "Chapter 2 outline approved",
        "notes": "Literature Review outline approved; proceed to full draft.",
    },
    {
        "date": "2026-03-10",
        "title": "Methodology feedback",
        "notes": "Feedback on methodology chapter: strengthen the validation plan.",
    },
]

SAMPLE_DEADLINES = [
    {"date": "2026-03-15", "title": "Literature review draft"},
    {"date": "2026-05-01", "title": "Methodology draft"},
    {"date": "2026-09-30", "title": "Full thesis draft"},
    {"date": "2026-12-15", "title": "Final submission"},
]

# Synthesis matrix, one entry per theme. Each entry summarises what the
# papers in that theme agree on, where they conflict, the key gap, and the
# implication for the thesis. Wording is drawn from the papers' own findings.
SYNTHESIS = {
    "Diagnosis": {
        "agrees": "Deep learning matches clinicians on specific diagnostic tasks "
        "(Nagendran et al.; Liu et al.; De Fauw et al.).",
        "conflicts": "Nagendran et al. note evidence quality varies widely, so "
        "'matches clinicians' does not mean ready for every clinic.",
        "gap": "Head-to-head comparisons rarely test the same model in a new "
        "hospital or on a different patient population.",
        "implication": "Frame the thesis around validated, setting-specific "
        "diagnostic performance rather than headline accuracy.",
    },
    "Imaging": {
        "agrees": "CNNs reach expert-level performance on screening and detection "
        "tasks — mammography (McKinney et al.), skin lesions (Esteva et al.), "
        "chest X-rays (Rajpurkar et al.) and retinopathy (Gulshan et al.).",
        "conflicts": "Seyyed-Kalantari et al. show the same chest X-ray models "
        "underperform on patient subgroups, so aggregate accuracy hides gaps.",
        "gap": "Fairness and subgroup performance are rarely reported alongside "
        "overall accuracy.",
        "implication": "Any imaging claim in the thesis must report subgroup "
        "results, not just overall sensitivity/specificity.",
    },
    "Clinical Prediction": {
        "agrees": "EHR models predict mortality, readmission, length of stay and "
        "AKI well ahead of the event (Rajkomar et al.; Tomašev et al.; "
        "Miotto et al.; Shickel et al.).",
        "conflicts": "Reported gains are mostly against weak baselines and on "
        "single-site data, so real-world benefit is less certain.",
        "gap": "Almost no longitudinal evidence that predictions change patient "
        "outcomes after deployment.",
        "implication": "Position prediction as a decision-support step, and "
        "require outcome evidence before claiming clinical benefit.",
    },
    "Ethics & Bias": {
        "agrees": "Bias is a real, measured harm, not a hypothetical risk "
        "(Obermeyer et al.), and ethical frameworks exist to address it "
        "(Char et al.; Vayena et al.).",
        "conflicts": "Frameworks describe what should happen; audits show what "
        "actually happens in deployed systems — the two rarely meet.",
        "gap": "No standard fairness-audit step is built into deployment "
        "pipelines.",
        "implication": "Make a fairness audit an explicit thesis contribution, "
        "not an afterthought chapter.",
    },
    "Deployment": {
        "agrees": "Translation fails on governance, workflow and validation, not "
        "on model accuracy (Kelly et al.; Sendak et al.; Wiens et al.).",
        "conflicts": "Roadmaps and checklists (Wiens et al.) are widely cited but "
        "seldom evaluated in live clinical settings.",
        "gap": "Clinician-in-the-loop workflows and model-drift monitoring are "
        "under-studied (Challen et al.).",
        "implication": "The thesis should treat deployment — governance, "
        "monitoring, drift — as a research problem, not an implementation detail.",
    },
    "Other": {
        "agrees": "No papers are filed under Other in the sample set.",
        "conflicts": "—",
        "gap": "—",
        "implication": "File papers here only when they fit none of the five themes.",
    },
}

GAPS = [
    {
        "title": "External validation in low-resource settings",
        "detail": "Most models are validated on data from the hospital that built "
        "them. Performance in low-resource settings, with different equipment "
        "and patient populations, is largely untested.",
        "related": "Imaging, Diagnosis",
    },
    {
        "title": "Fairness auditing in deployment",
        "detail": "Subgroup performance gaps are documented (Seyyed-Kalantari et "
        "al.; Obermeyer et al.) but no standard audit runs before a model "
        "ships.",
        "related": "Ethics & Bias, Imaging",
    },
    {
        "title": "Clinician-in-the-loop workflows",
        "detail": "Little research on how clinicians actually use model outputs "
        "in a consultation — when they override, trust, or ignore them.",
        "related": "Deployment, Diagnosis",
    },
    {
        "title": "Longitudinal outcomes after deployment",
        "detail": "Studies report prediction accuracy, not whether patients do "
        "better months after the model goes live.",
        "related": "Clinical Prediction, Deployment",
    },
    {
        "title": "Explainability for high-stakes diagnosis",
        "detail": "For a diagnosis that changes treatment, clinicians need reasons "
        "they can check — current explanations rarely meet that bar.",
        "related": "Diagnosis, Imaging",
    },
    {
        "title": "Data quality / EHR missingness handling",
        "detail": "EHR data is incomplete in systematic ways. How missingness is "
        "handled changes predictions, yet it is rarely reported.",
        "related": "Clinical Prediction, Ethics & Bias",
    },
]


def load_sample_data() -> dict:
    """Return a fresh deep copy of the canonical sample data."""
    return {
        "papers": copy.deepcopy(SAMPLE_PAPERS),
        "chapters": copy.deepcopy(SAMPLE_CHAPTERS),
        "meetings": copy.deepcopy(SAMPLE_MEETINGS),
        "deadlines": copy.deepcopy(SAMPLE_DEADLINES),
    }


def word_totals(chapters: list) -> dict:
    """Compute thesis word-count totals from a chapter list."""
    target = sum(c["target"] for c in chapters)
    actual = sum(c["actual"] for c in chapters)
    remaining = target - actual
    pct = round(100.0 * actual / target, 1) if target else 0.0
    return {"target": target, "actual": actual, "remaining": remaining, "pct": pct}


def status_counts(papers: list) -> dict:
    return {s: sum(1 for p in papers if p["status"] == s) for s in STATUSES}


def theme_counts(papers: list) -> dict:
    return {t: sum(1 for p in papers if p["theme"] == t) for t in THEMES}


class Store:
    """Loads/saves the dashboard data to data.json next to this file."""

    def __init__(self, path: str = DATA_FILE):
        self.path = path
        self.data = self.load()

    def load(self) -> dict:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # Tolerate an older/incomplete file: fill missing keys.
                sample = load_sample_data()
                for key in sample:
                    data.setdefault(key, sample[key])
                return data
            except (json.JSONDecodeError, OSError):
                pass
        data = load_sample_data()
        self.data = data
        self.save()
        return data

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def reset_to_sample(self) -> None:
        self.data = load_sample_data()
        self.save()

    def clear_all(self) -> None:
        self.data = {"papers": [], "chapters": [], "meetings": [], "deadlines": []}
        self.save()

    # -- papers -----------------------------------------------------------
    def next_paper_id(self) -> int:
        ids = [p["id"] for p in self.data["papers"] if isinstance(p.get("id"), int)]
        return (max(ids) + 1) if ids else 1

    def upsert_paper(self, paper: dict) -> None:
        if paper.get("id") is None:
            paper["id"] = self.next_paper_id()
            self.data["papers"].append(paper)
        else:
            for i, existing in enumerate(self.data["papers"]):
                if existing["id"] == paper["id"]:
                    self.data["papers"][i] = paper
                    break
            else:
                self.data["papers"].append(paper)
        self.save()

    def delete_paper(self, paper_id: int) -> None:
        self.data["papers"] = [p for p in self.data["papers"] if p["id"] != paper_id]
        self.save()

    def export_papers_csv(self, path: str = CSV_FILE) -> str:
        import csv

        fields = [
            "id", "authors", "year", "title", "journal",
            "theme", "method", "finding", "relevance", "status",
        ]
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for paper in self.data["papers"]:
                writer.writerow({k: paper.get(k, "") for k in fields})
        return path
