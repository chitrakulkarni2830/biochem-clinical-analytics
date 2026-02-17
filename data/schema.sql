-- Bio-Digital Diagnostics: Relational Schema
-- Updated for Molecular Metadata and Real Clinical Integration
PRAGMA foreign_keys = ON;
-- Patient Demographics
CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id TEXT UNIQUE NOT NULL,
    age INTEGER,
    gender TEXT,
    bio_baseline_date DATE DEFAULT CURRENT_DATE
);
-- Molecular Metadata (Integrated from PubChem)
CREATE TABLE IF NOT EXISTS molecular_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    biomarker_name TEXT UNIQUE NOT NULL,
    molecular_weight REAL,
    molecular_formula TEXT,
    inchikey TEXT
);
-- Relational ICD Code Mapping
CREATE TABLE IF NOT EXISTS diseases (
    icd_code TEXT PRIMARY KEY,
    disease_name TEXT NOT NULL,
    category TEXT
);
-- Primary Biomarker Data
CREATE TABLE IF NOT EXISTS biomarker_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    measurement_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    hba1c REAL,
    serum_creatinine REAL,
    hemoglobin REAL,
    crp REAL,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);
-- Enzyme Kinetics Observations
CREATE TABLE IF NOT EXISTS kinetic_logs (
    kinetic_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    enzyme_name TEXT NOT NULL,
    observation_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    km REAL,
    vmax REAL,
    vmax_km_ratio REAL GENERATED ALWAYS AS (vmax / km) VIRTUAL,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);
-- Clinical Outcomes
CREATE TABLE IF NOT EXISTS clinical_outcomes (
    outcome_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    icd_code TEXT NOT NULL,
    diagnosis_date DATE,
    severity_index INTEGER,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (icd_code) REFERENCES diseases(icd_code)
);