# CMP7005 PRAC1 – Hypertension Risk Analytics and Decision-Support Application

**Student Name:** Ashid Anapalliyalil  
**Student ID:** ST20350721  
**Module:** CMP7005 – Programming for Data Analysis  
**Academic Year:** 2026/27  

---

## Project Overview

This project analyses an anonymised primary-care dataset of 5,000 patients to understand factors associated with hypertension and delivers an interactive Streamlit application that clinical staff (GPs and practice nurses) can use as an educational and decision-support tool.

**Important:** The application is **not** a diagnostic or individual risk-prediction device.

---

## Repository Structure

```
├── 01_Hypertension_Risk_Analytics.ipynb   # Full EDA notebook (Tasks 1–4)
├── 02_Hypertension_Dataset.csv            # Source dataset (5,000 records)
├── 03_Streamlit_Dashboard.py              # Interactive clinical dashboard
├── 04_Requirements.txt                    # Python dependencies
└── 05_README.md                           # This file
```

---

## How to Run

### 1. Install dependencies
```bash
pip install -r 04_Requirements.txt
```

### 2. Explore the analysis
Open `01_Hypertension_Risk_Analytics.ipynb` in Jupyter / VS Code / Google Colab and run all cells.

### 3. Launch the Streamlit application
```bash
streamlit run 03_Streamlit_Dashboard.py
```
The app opens in the browser. Use the sidebar to switch between:
- **Data Overview** – population summary and data-quality notes
- **Interactive Exploration** – filterable prevalence charts and clinical-marker comparisons
- **About / Limitations**

---

## Research Questions Addressed

1. Demographic differences in hypertension prevalence (gender and age)
2. Relationship of lifestyle factors (activity, salt, smoking, alcohol, stress, sleep) with hypertension
3. Role of family history, BMI, waist circumference and clinical markers
4. Value of engineered blood-pressure features (Pulse Pressure, Mean Arterial Pressure)

---

## Key Preprocessing Decisions

| Issue | Decision | Rationale |
|-------|----------|-----------|
| Alcohol ~27% missing | Explicit “Unknown” category | Avoids bias from mode imputation |
| Continuous clinical variables 2–4% missing | Median imputation | Robust, preserves original scale |
| Systolic and Diastolic BP | Engineered into Pulse Pressure and MAP | Clinically meaningful; avoids circular use as predictors of the binary label |
| Scaling / normalisation | **Not applied** | Required for clinically interpretable EDA |

---

## Version Control

All development was tracked with Git.  
**Repository URL:** https://github.com/AshidAnapalliyalil/CMP7005-Hypertension-Risk-Analytics  

The repository shows regular commits with clear, descriptive messages and an organised structure matching the five required submission files.

---

---

## Contact

Module leader: amprsd@cardiffmet.ac.uk
