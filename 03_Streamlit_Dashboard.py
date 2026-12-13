"""
CMP7005 PRAC1 – Hypertension Risk Analytics
Streamlit Decision-Support Dashboard for Clinical Staff

This application is an educational / decision-support tool.
It is NOT a medical diagnostic or prediction device.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ------------------------------------------------------------
# Page configuration
# ------------------------------------------------------------
st.set_page_config(
    page_title="Hypertension Risk Analytics",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------
# Data loading & light preprocessing (mirrors notebook logic)
# ------------------------------------------------------------
@st.cache_data
def load_data():
    path = Path(__file__).parent / "02_Hypertension_Dataset.csv"
    df = pd.read_csv(path)

    # Alcohol missing → explicit category
    df["Alcohol_Consumption"] = df["Alcohol_Consumption"].fillna("Unknown")

    # Median imputation for continuous clinical vars
    cont_cols = [
        "Waist_Circumference_cm", "Sleep_Hours",
        "Creatinine_mg_dL", "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL"
    ]
    for col in cont_cols:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())

    for col in ["Salt_Intake", "Stress_Level"]:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].mode()[0])

    # Engineered features
    df["Pulse_Pressure"] = df["Systolic_BP_mmHg"] - df["Diastolic_BP_mmHg"]
    df["MAP"] = df["Diastolic_BP_mmHg"] + (df["Pulse_Pressure"] / 3)

    def bmi_cat(b):
        if b < 18.5:
            return "Underweight"
        elif b < 25:
            return "Normal"
        elif b < 30:
            return "Overweight"
        else:
            return "Obese"
    df["BMI_Category"] = df["BMI"].apply(bmi_cat)

    df["Age_Group"] = pd.cut(
        df["Age"],
        bins=[0, 30, 45, 60, 75, 100],
        labels=["18-30", "31-45", "46-60", "61-75", "75+"]
    )
    df["HTN_Binary"] = (df["Hypertension"] == "Yes").astype(int)
    return df


df = load_data()

# ------------------------------------------------------------
# Sidebar navigation
# ------------------------------------------------------------
st.sidebar.title("Navigation")
section = st.sidebar.radio(
    "Select section",
    ["1. Data Overview", "2. Interactive Exploration", "About / Limitations"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "This tool is for educational and decision-support use only. "
    "It does not diagnose or predict hypertension for individual patients."
)

# ------------------------------------------------------------
# SECTION 1 – Data Overview
# ------------------------------------------------------------
if section == "1. Data Overview":
    st.title("🩺 Hypertension Risk Analytics – Data Overview")
    st.markdown(
        "This section provides clinicians with a clear picture of the patient "
        "population and the key data-quality decisions made before analysis."
    )

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Patients", f"{len(df):,}")
    with col2:
        prev = df["HTN_Binary"].mean() * 100
        st.metric("Hypertension Prevalence", f"{prev:.1f}%")
    with col3:
        st.metric("Age Range", f"{df['Age'].min():.0f} – {df['Age'].max():.0f} yrs")
    with col4:
        female_pct = (df["Gender"] == "Female").mean() * 100
        st.metric("% Female", f"{female_pct:.1f}%")

    st.markdown("---")

    # Two-column layout
    left, right = st.columns(2)

    with left:
        st.subheader("Blood Pressure Category Distribution")
        order = ["Normal", "Elevated", "Stage 1 Hypertension", "Stage 2 Hypertension"]
        counts = df["BP_Category"].value_counts().reindex(order)
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(x=counts.index, y=counts.values, palette="Blues", ax=ax)
        ax.set_ylabel("Number of patients")
        ax.tick_params(axis="x", rotation=25)
        st.pyplot(fig)
        plt.close()

        st.markdown(
            "**Clinical note:** The “Elevated” group represents patients who "
            "do not yet meet the diagnostic threshold for hypertension but "
            "are at higher risk of progression – an important prevention target."
        )

    with right:
        st.subheader("Gender & Age Profile")
        fig, axes = plt.subplots(1, 2, figsize=(8, 4))
        # Gender
        gender_counts = df["Gender"].value_counts()
        axes[0].pie(gender_counts, labels=gender_counts.index, autopct="%1.1f%%",
                    colors=["#3498db", "#e74c3c"], startangle=90)
        axes[0].set_title("Gender")
        # Age groups
        age_counts = df["Age_Group"].value_counts().sort_index()
        sns.barplot(x=age_counts.index.astype(str), y=age_counts.values,
                    color="steelblue", ax=axes[1])
        axes[1].set_title("Age Group")
        axes[1].tick_params(axis="x", rotation=30)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    st.markdown("---")
    st.subheader("Key Data-Quality Decisions")
    st.markdown(
        """
        | Issue | Decision | Why it matters clinically |
        |-------|----------|---------------------------|
        | Alcohol consumption ~27% missing | Coded as explicit “Unknown” category | Avoids inventing drinking behaviour; preserves transparency |
        | Continuous clinical variables (glucose, cholesterol, etc.) 2–4% missing | Median imputation | Keeps original measurement units and sample size |
        | Raw systolic / diastolic BP | Used to engineer Pulse Pressure & MAP; not used as direct predictors of the binary label | Prevents circular reasoning; adds clinically meaningful features |
        """
    )

# ------------------------------------------------------------
# SECTION 2 – Interactive Exploration
# ------------------------------------------------------------
elif section == "2. Interactive Exploration":
    st.title("🔍 Interactive Exploration of Risk Patterns")
    st.markdown(
        "Select filters and variables below to explore how demographic, "
        "lifestyle and clinical factors relate to hypertension in this cohort."
    )

    # ---- Filters ----
    st.sidebar.markdown("### Filters")
    gender_filter = st.sidebar.multiselect(
        "Gender", options=df["Gender"].unique().tolist(),
        default=df["Gender"].unique().tolist()
    )
    age_filter = st.sidebar.multiselect(
        "Age Group", options=df["Age_Group"].cat.categories.tolist(),
        default=df["Age_Group"].cat.categories.tolist()
    )
    htn_filter = st.sidebar.multiselect(
        "Hypertension Status", options=["Yes", "No"],
        default=["Yes", "No"]
    )

    mask = (
        df["Gender"].isin(gender_filter) &
        df["Age_Group"].isin(age_filter) &
        df["Hypertension"].isin(htn_filter)
    )
    dff = df[mask]
    st.caption(f"Showing **{len(dff):,}** of {len(df):,} patients after filters.")

    # ---- Variable selector ----
    st.subheader("1. Prevalence by Selected Factor")
    factor = st.selectbox(
        "Choose a factor to examine",
        [
            "Age_Group", "Gender", "BMI_Category", "Physical_Activity",
            "Salt_Intake", "Smoking_Status", "Alcohol_Consumption",
            "Stress_Level", "Family_History_HTN"
        ]
    )

    if len(dff) > 0:
        ct = pd.crosstab(dff[factor], dff["Hypertension"], normalize="index") * 100
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ct.plot(kind="bar", ax=ax, color=["#2ecc71", "#e74c3c"])
        ax.set_ylabel("Percentage (%)")
        ax.set_title(f"Hypertension Prevalence by {factor}")
        ax.legend(title="Hypertension")
        ax.tick_params(axis="x", rotation=30)
        st.pyplot(fig)
        plt.close()

        # Numeric summary table
        summary = (
            dff.groupby(factor)["HTN_Binary"]
            .agg(Prevalence=lambda x: round(x.mean() * 100, 1), N="count")
            .sort_values("Prevalence", ascending=False)
        )
        st.dataframe(summary, use_container_width=True)
    else:
        st.warning("No patients match the current filter combination.")

    st.markdown("---")
    st.subheader("2. Continuous Clinical Markers")
    cont_var = st.selectbox(
        "Select continuous variable",
        [
            "BMI", "Waist_Circumference_cm", "Sleep_Hours",
            "Systolic_BP_mmHg", "Diastolic_BP_mmHg",
            "Pulse_Pressure", "MAP",
            "Creatinine_mg_dL", "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL"
        ]
    )

    if len(dff) > 0:
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.boxplot(data=dff, x="Hypertension", y=cont_var,
                    palette=["#2ecc71", "#e74c3c"], ax=ax)
        ax.set_title(f"{cont_var} by Hypertension Status")
        st.pyplot(fig)
        plt.close()

        means = dff.groupby("Hypertension")[cont_var].mean().round(1)
        st.write("Group means:", means.to_dict())

    st.markdown("---")
    st.subheader("3. Quick Insight Cards")
    c1, c2, c3 = st.columns(3)
    with c1:
        fam_yes = dff.loc[dff["Family_History_HTN"] == "Yes", "HTN_Binary"].mean() * 100
        fam_no = dff.loc[dff["Family_History_HTN"] == "No", "HTN_Binary"].mean() * 100
        st.metric("Prevalence – Family History Yes", f"{fam_yes:.1f}%")
        st.caption(f"vs {fam_no:.1f}% when No family history")
    with c2:
        obese = dff.loc[dff["BMI_Category"] == "Obese", "HTN_Binary"].mean() * 100
        normal = dff.loc[dff["BMI_Category"] == "Normal", "HTN_Binary"].mean() * 100
        st.metric("Prevalence – Obese", f"{obese:.1f}%")
        st.caption(f"vs {normal:.1f}% in Normal BMI")
    with c3:
        sed = dff.loc[dff["Physical_Activity"] == "Sedentary", "HTN_Binary"].mean() * 100
        act = dff.loc[dff["Physical_Activity"] == "Active", "HTN_Binary"].mean() * 100
        st.metric("Prevalence – Sedentary", f"{sed:.1f}%")
        st.caption(f"vs {act:.1f}% when Active")

# ------------------------------------------------------------
# About / Limitations
# ------------------------------------------------------------
else:
    st.title("About this Application & Limitations")
    st.markdown(
        """
        ### Purpose
        This Streamlit application supports GPs and practice nurses in understanding
        hypertension patterns within their own anonymised patient cohort. It is an
        **educational and decision-support tool**, not a diagnostic system.

        ### Intended users
        - Practice nurses performing cardiovascular risk reviews  
        - GPs reviewing population-level risk factors  
        - Clinical leads planning prevention activities  

        ### Main findings the app surfaces
        - Strong age gradient in hypertension prevalence  
        - Clear association with family history, obesity and sedentary behaviour  
        - Lifestyle factors (salt, smoking, stress) that are amenable to brief intervention  
        - Engineered blood-pressure features (Pulse Pressure, MAP) that add clinical nuance  

        ### Limitations
        - Cross-sectional data – associations only, not causation  
        - Alcohol consumption has substantial missingness  
        - No medication, comorbidity or ethnicity data available  
        - The binary Hypertension label is derived from the same BP readings used to create categories; circularity is avoided by focusing on patterns rather than prediction  

        ### How to run locally
        ```bash
        pip install -r 04_Requirements.txt
        streamlit run 03_Streamlit_Dashboard.py
        ```
        """
    )

# Footer
st.markdown("---")
st.caption("CMP7005 PRAC1 | Hypertension Risk Analytics | For educational use only")
