# Bio-Digital Diagnostics: Mapping Molecular Signatures to Clinical Outcomes

## 🔬 The Vision
Bio-Digital Diagnostics is a technical framework designed to move biochemical analysis beyond "static" lab results. By integrating real-world biochemical data with computational modeling, this project identifies **Biochemical Drift**—the subtle, non-linear fluctuations in enzyme kinetics and metabolic markers that precede symptomatic disease.

This framework is built to help clinicians visualize high-dimensional biological data through a predictive lens, specifically focusing on **Metabolic Syndrome** and **Renal Health**.

---

## 🚀 Key Features
- **Real Data Integration**: Direct connectivity with the **PubChem PUG REST API** for molecular metadata.
- **Clinical Ingestion**: Automated loading and preprocessing of real-world **Chronic Kidney Disease (CKD)** clinical datasets.
- **Predictive Scoring**: A weighted diagnostic risk engine calibrated for real clinical ranges.
- **Biochemical Drift Analysis**: Longitudinal rate-of-change calculations to identify early-stage trajectory shifts.
- **ICD-10 Mapping**: Automatic translation of clinical findings into standardized medical codes (e.g., `N18.9`).

---

## 📂 Project Structure
```text
├── data/               # Relational schema (SQL) and real clinical datasets (CSV/JSON)
├── docs/               # Project reports, regulatory insights, and technical walkthroughs
├── outcomes/           # Final clinical risk reports and diagnostic plots
│   └── plots/          # Generated visualizations (Risk distribution, Biochemistry correlations)
├── scripts/            # Core Python pipeline (API fetchers, Transformers, Risk Scorer)
└── README.md           # Project overview and setup
```

---

## 🛠️ Technical Stack
- **Domain**: Cheminformatics, Molecular Pathology, Clinical Research.
- **Data**: Python (Pandas, NumPy), SQL (SQLite).
- **Visualization**: Matplotlib, Seaborn (Prototyped for Tableau).
- **APIs**: PubChem PUG REST.

---

## 🚦 Getting Started

### 1. Prerequisites
- Python 3.x
- `pandas`, `numpy`, `matplotlib`, `seaborn`, `requests`

### 2. Installation
```bash
pip install pandas numpy matplotlib seaborn requests
```

### 3. Run the Pipeline
First, fetch the real-world data and metadata:
```bash
python3 scripts/fetch_real_data.py
python3 scripts/ckd_data_loader.py
```
Then, validate the system and generate the clinical report:
```bash
python3 scripts/validate_system.py
python3 scripts/generate_report.py
```
Finally, generate the analytical plots:
```bash
python3 scripts/visualize_results.py
```

---

## 📑 Documentation
- **[Project Report](docs/project_report.md)**: Detailed vision, architecture, and outcomes.
- **[Regulatory Insights](docs/regulatory_insights.md)**: Guidance on HIPAA, SaMD, and clinical deployment.

---
**Developed by MSc Biochemistry Graduate (Pune) transitioning into Data Analysis.** 
Applying a "molecular lens" to the world of Big Data.
