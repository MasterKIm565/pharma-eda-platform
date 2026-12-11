[README.md](https://github.com/user-attachments/files/25181802/README.md)
# 🔬 Pharma EDA Platform

**Exploratory Data Analysis Platform for Pharmaceutical Quality Control & CMC Applications**

[![Live Demo](https://img.shields.io/badge/Live-Demo-brightgreen)](https://your-username.github.io/pharma-eda-platform/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 📌 Project Overview

A comprehensive web-based statistical analysis platform designed for pharmaceutical quality control professionals. 
This tool provides essential statistical methods required for CMC (Chemistry, Manufacturing, and Controls) comparability studies, 
process validation, and regulatory submissions.

**Key Highlight:** AI-powered result interpretation using Google Gemini API for real-time statistical guidance.

---

## ✨ Features

### Core Statistical Analyses
- **TOST (Two One-Sided Test)** - Equivalence testing for tech transfer and comparability studies
- **ANOVA** - Analysis of variance for multi-group comparisons
- **SPC (Statistical Process Control)** - Real-time process monitoring with control charts
- **Process Capability** - Cp, Cpk analysis for validation studies

### Advanced Features
- **Data Explorer** - 6 visualization types (Histogram, Box Plot, Scatter, Bar, Line, Violin)
- **Multi-Variable Analysis** - Dynamic variable addition with correlation and trend analysis
- **AI Assistant** - Google Gemini integration for automated result interpretation
- **Interactive Visualizations** - Powered by Plotly.js for publication-quality charts

---

## 🎯 Use Cases

- Technology Transfer Validation
- Process Performance Qualification (PPQ)
- CMC Comparability Studies
- Bioequivalence Testing
- Scale-up/Scale-down Validation

---

## 🛠️ Technology Stack

- **Frontend:** HTML5, CSS3, JavaScript
- **Visualization:** Plotly.js
- **AI Integration:** Google Gemini API
- **Hosting:** GitHub Pages

---

## 🚀 Quick Start

### Use Online (Recommended)
Visit the [Live Demo](https://your-username.github.io/pharma-eda-platform/)

### Run Locally
```bash
git clone https://github.com/your-username/pharma-eda-platform.git
cd pharma-eda-platform
open index.html
```

---How to open the program
Copilot said: # How to Run This Program This is
How to Run This Program
This is a standalone HTML file that runs entirely in your web browser. Here are the ways to use it:

Option 1: Direct Browser Access (Easiest)
Go to GitHub: https://github.com/MasterKIm565/pharma-eda-platform
Click on pharma_eda_platform_v2.html
Click the "Raw" button
The file will display in your browser
Alternatively, right-click → "Save as" to download it locally
Option 2: Download and Open Locally
Download the file from the repository
Double-click pharma_eda_platform_v2.html to open it in your default browser
Or drag it into any modern web browser (Chrome, Firefox, Safari, Edge)
Option 3: Run via Local Server (Recommended for File Uploads)
If you want to upload Excel/CSV files:

Using Python:

bash
# Python 3
python -m http.server 8000

# Python 2
python -m SimpleHTTPServer 8000
Then open: http://localhost:8000/pharma_eda_platform_v2.html

System Requirements
✅ Modern web browser (Chrome, Firefox, Safari, Edge)
✅ Internet connection (to load external libraries: Plotly, PapaParse, XLSX)
✅ Claude API Key (for AI interpretation features)
Initial Setup
Save Claude API Key (optional, for AI features):

Paste your Claude API key in the top-right input field
Click "Save"
Select Sample Type: Choose from API, Finished Product, In-Process, Stability, Validation, Cleaning, or Method

Enter Data:

Upload Excel/CSV file, OR
Paste comma-separated values manually
Run Analysis: Click "Run Analysis" or "AI Interpretation"



## 📖 How to Use program

1. **Select Analysis Type** - Choose from navigation tabs
2. **Input Data** - Enter comma-separated values
3. **Run Analysis** - Click the analysis button
4. **AI Interpretation** - Click "Ask AI to Interpret" for expert insights

---

## 👤 Author

**Kim Namhyuk (김남혁)**
- 🎓 Biotechnology Student
- 🔬 Pharmaceutical Quality Control & Process Analytics
- 💼 Seeking QC positions in pharmaceutical industry

---

## 📄 License

MIT License - See LICENSE file for details

---

**⭐ Star this repo if you find it useful!**

## GMP AI Skills ([`gmp-ai-skills/`](gmp-ai-skills/))

AI skills, agents and Python tools I built from validation work at a biologics CDMO and from studying recent GMP guideline revisions (PIC/S PI 006-4, Annex 1 and PI 058-1, draft Annex 11 and Annex 22, the Annex 15 revision concept paper). The same content is also in `gmp-ai-skills.zip`.

> **Principle: the model drafts and explains. Fixed code computes. A person approves.**
> This follows the direction of the EU GMP Annex 22 **draft** (2025, not yet in force): generative AI is not used for critical GMP decisions, outputs stay traceable to the source, low-confidence results go to a human, and testing is independent of the builder.

### 1. Python tools (deterministic code)

| Tool | What it does | Evidence |
|---|---|---|
| [**gmp_stats**](gmp-ai-skills/tools/gmp_stats) (statistics engine) | Control charts (I-MR, X̄-R, Western Electric and Nelson trend rules), process capability (Cp/Cpk/Pp/Ppk with Ppk 95% CI), equivalence testing (Welch TOST), one-way ANOVA with Levene's test, and stability batch poolability (ANCOVA at the 0.25 level). Every run writes a JSON record with the input file SHA-256, tool version and run time. | 8 known-answer tests pass |
| [**br_ocr**](gmp-ai-skills/tools/br_ocr) (handwritten batch-record OCR review) | Finds each field value on scanned handwritten batch records (two independent reads), checks for single-line corrections (GDP), missing entries, out-of-range values and yield recalculation mismatches, and routes findings to a **human review sheet** that shows the page image next to every value. Only reviewer-confirmed data goes on to gmp_stats. | 20 synthetic pages: 105/120 numeric fields read exactly; 0 fields that needed a human were missed ([analysis report](gmp-ai-skills/tools/br_ocr/output/analysis_report.md)) |

br_ocr revision history: v1 (single read) misread 48.9 as 43.9 with high confidence and let it pass. v2 added a second independent read and a wider yield cross-check, which closed that gap. **OCR confidence alone was not a safe gate.** (Synthetic data and a small sample: these numbers show the method, not real-world performance.)

### 2. Agents

| Agent | Role |
|---|---|
| [**guideline-monitor**](gmp-ai-skills/agents/guideline-monitor.md) | Tracks EU, PIC/S, ICH, FDA and MFDS revisions by stage (concept paper / draft / adopted / in force). Facts come only from issuing-body originals; secondary sources are marked "verify". |
| [**sop-gap-analyzer**](gmp-ai-skills/agents/sop-gap-analyzer.md) | Compares revised requirements with site SOPs, VMP and templates clause by clause, and tabulates gap, risk (High/Medium/Low), action and owner. Site documents are read locally only. |
| [**critic**](gmp-ai-skills/agents/critic.md) | Independent reviewer that checks both outputs line by line against the originals for unsupported figures, draft-vs-in-force confusion and overstatement. Returns PASS or REWORK and never edits. |

In practice: 7 recent revisions and concept papers compared with 5 site documents; 18 items reviewed, 12 gaps found (High 4 / Medium 7 / Low 1). Site documents and detailed results are not published.

### 3. Skills (Claude SKILL.md)

| Skill | Use |
|---|---|
| gmp-stats-engine | Picks the statistical method, runs gmp_stats and quotes the JSON output as is. The model never computes numbers itself. |
| br-ocr-review | Runs the handwritten BR OCR review pipeline within a defined intended use (non-critical support, human confirmation). |
| gmp-process-spc | Interpretation rules for SPC, capability and CPV, with JMP menu paths. |
| gmp-csv-assessment | Computerized system validation planning based on GAMP 5, Annex 11 and 21 CFR Part 11. |
| gmp-deviation-capa | Root cause analysis (5-Why, fishbone, FTA) and CAPA effectiveness checks. |
| gmp-guideline-mentor | Guideline clause commentary: background → requirement → practice → judgement → interview questions. |
| gmp-wiki | Builds a cumulative knowledge base from guideline originals and development documents (concept papers, etc.). |
| reg-change-briefing | Revision briefings with timeline, cause chain, impact matrix and CDMO cases. |
| santa-method-gmp | Two independent reviewers check a document against the same criteria; both must pass. |
| floorplan-3d-ppt | Turns storage and chamber floor plans into 3D isometric temperature-mapping sensor layouts in PowerPoint. |

### 4. Validation status and limits
- Nothing in this folder is validated for GMP use. Using gmp_stats for GMP decisions requires a defined intended use and CSV (GAMP 5 Category 5). Until then, use it for trending and investigation support, and reconcile decision values with a validated tool such as JMP.
- br_ocr never writes into a GMP record. Real company records stay in company-approved systems and AI tools.
- Skills built on a former employer's internal forms are not published.

### References
- EU GMP Annex 22, Annex 11 and Chapter 4 drafts (EC and PIC/S consultation, July 2025); EMA multistakeholder workshop report EMA/156789/2026
- PIC/S PI 006-4 (in force 1 Oct 2026), PI 058-1; ICH Q1 (Step 4, 17 Nov 2026), ICH Q1E
- Agarwal et al., arXiv:2601.04368 (BMR structuring, layered validation, human in the loop); IJIDeM 2026, doi:10.1007/s12008-026-02513-9 (industrial handwriting recognition: confidence is not enough, human validation needed)

Author: Kim Namhyeok
