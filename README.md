# AI Resume & Job Description Skill-Gap Analyzer

An end-to-end Machine Learning & Natural Language Processing (NLP) web application that analyzes candidate resumes against job descriptions (JDs), calculates percentage match scores, categorizes skills (Matched, Partially Matched, Missing), and provides actionable career coaching advice.

---

## 🌟 Key Features

1. **Semantic Skill Matching**:
   - Matches acronyms and synonyms (e.g., `ML` ↔ `Machine Learning`, `GCP` ↔ `Google Cloud Platform`, `K8s` ↔ `Kubernetes`).
2. **Weighted Match Score Formula**:
   $$\text{Match Score} = \frac{\text{Matched} + 0.5 \times \text{Partially Matched}}{\text{Total Required Skills}} \times 100$$
3. **Structured Skill Classification**:
   - **Matched**: Directly present in the candidate resume.
   - **Partially Matched**: Related or domain-level experience found, but not explicit tool usage.
   - **Missing**: Skill absent from resume.
4. **Actionable Career Advice**: Tailored, practical recommendations for bridging missing & partial skill gaps.
5. **Interactive Web Dashboard**: Streamlit interface with dark glassmorphic UI, donut charts, PDF/DOCX file parsing, sample roles, and exportable Markdown reports.

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Automated Unit Tests
```bash
pytest tests/
```

### 3. Launch Web Dashboard
```bash
streamlit run app.py
```

---

## 📂 Project Structure

```
resume-skill-gap-analyzer/
├── data/
│   ├── skills_taxonomy.json    # Taxonomy database mapping canonical skills & synonyms
│   └── sample_jds/             # Pre-loaded sample job descriptions
├── src/
│   ├── pdf_parser.py           # Extracts clean text from PDF, DOCX, and TXT files
│   ├── skill_extractor.py     # NLP skill and requirement extraction engine
│   ├── semantic_matcher.py    # Semantic matching, classification & scoring algorithm
│   └── report_generator.py    # Formats structured Markdown skill-gap report & advice
├── tests/
│   └── test_matcher.py         # Unit tests validating score calculation & taxonomy
├── app.py                      # Streamlit dark glassmorphism dashboard
├── requirements.txt            # Python package dependencies
└── README.md                   # Documentation
```
