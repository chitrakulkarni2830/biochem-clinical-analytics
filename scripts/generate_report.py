import pandas as pd
import os
from transform import BioDiagnosticsTransformer
from risk_score import DiagnosticRiskScorer
from icd_mapper import map_diagnosis_to_icd

def generate_report():
    print("Generating Clinical Risk Report...")
    
    # Paths
    base_dir = os.path.dirname(__file__)
    data_path = os.path.join(base_dir, '../data/processed_ckd_data.csv')
    out_path = os.path.join(base_dir, '../outcomes/clinical_risk_report.csv')
    
    if not os.path.exists(data_path):
        print("Data source not found. Run loader first.")
        return

    # 1. Load & Transform
    df = pd.read_csv(data_path)
    transformer = BioDiagnosticsTransformer(df)
    df = transformer.normalize_biomarkers()
    
    # 2. Score
    scorer = DiagnosticRiskScorer()
    results = []
    
    for _, row in df.iterrows():
        features = {
            'serum_creatinine_zscore': row['serum_creatinine_zscore'],
            'hemoglobin_zscore': row['hemoglobin_zscore']
        }
        score = scorer.calculate_score(features)
        
        results.append({
            'patient_id': row['patient_id'],
            'risk_score': score,
            'risk_level': scorer.assess_risk_level(score),
            'icd_code': map_diagnosis_to_icd(row['diagnosis']),
            'serum_creatinine': row['serum_creatinine'],
            'hemoglobin': row['hemoglobin']
        })
    
    # 3. Save to Outcomes
    report_df = pd.DataFrame(results)
    report_df.to_csv(out_path, index=False)
    print(f"Outcome report saved to {out_path}")

if __name__ == "__main__":
    generate_report()
