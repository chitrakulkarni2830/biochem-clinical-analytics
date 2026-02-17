import pandas as pd
import json
import os
from transform import BioDiagnosticsTransformer
from risk_score import DiagnosticRiskScorer
from icd_mapper import map_diagnosis_to_icd

def validate_pipeline():
    print("--- Bio-Digital Diagnostics: System Validation ---")
    
    # 1. Load Real Data
    base_dir = os.path.dirname(__file__)
    data_path = os.path.join(base_dir, '../data/processed_ckd_data.csv')
    meta_path = os.path.join(base_dir, '../data/biomarker_metadata.json')
    
    if not os.path.exists(data_path) or not os.path.exists(meta_path):
        print("Error: Missing data files. Run fetchers first.")
        return

    df = pd.read_csv(data_path)
    with open(meta_path, 'r') as f:
        meta = json.load(f)

    print(f"Loaded {len(df)} patient records and {len(meta)} molecular metadata records.")

    # 2. Transform & Normalize
    transformer = BioDiagnosticsTransformer(df)
    df_transformed = transformer.normalize_biomarkers()
    
    # 3. Score & Map (First 5 records)
    scorer = DiagnosticRiskScorer()
    
    print("\nSample Results (Patient Risk & ICD Mapping):")
    print("-" * 50)
    
    for i in range(5):
        row = df_transformed.iloc[i]
        features = {
            'serum_creatinine_zscore': row['serum_creatinine_zscore'],
            'hemoglobin_zscore': row['hemoglobin_zscore']
        }
        
        score = scorer.calculate_score(features)
        icd = map_diagnosis_to_icd(row['diagnosis'])
        
        print(f"Patient {row['patient_id']} | Risk: {score} | Level: {scorer.assess_risk_level(score)} | ICD: {icd}")

if __name__ == "__main__":
    validate_pipeline()
