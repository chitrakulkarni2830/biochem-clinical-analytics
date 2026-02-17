import numpy as np

class DiagnosticRiskScorer:
    """
    Diagnostic Risk Scorer calibrated for real Clinical CKD ranges.
    """

    def __init__(self):
        # Calibrated weights for Renal Health focus
        self.weights = {
            'serum_creatinine_zscore': 0.40,  # High weight for creatinine in renal health
            'hemoglobin_zscore': -0.30,      # Inverse weight for anemia (lower hemo = higher risk)
            'age_scaled': 0.10,
            'bp_zscore': 0.20
        }

    def calculate_score(self, patient_features: dict):
        """
        Calculates a score based on Z-normalized features.
        """
        score = 0
        for feature, weight in self.weights.items():
            if feature in patient_features:
                val = patient_features[feature]
                # We want risk to increase as creatinine increases (positive zscore)
                # and risk to increase as hemoglobin decreases (negative zscore * negative weight)
                score += (val * weight)

        # Map to 0-100 scale using a sigmoid-like scaling
        # (Simplification: centered around 50 for average risk)
        final_score = 50 + (score * 10)
        return round(np.clip(final_score, 0, 100), 2)

    def assess_risk_level(self, score):
        if score < 40: return "Stable / Low Risk"
        if score < 65: return "Elevated / Monitoring Required"
        return "High / Critical (Possible Renal Impairment)"

if __name__ == "__main__":
    scorer = DiagnosticRiskScorer()
    
    # Example: High Creatinine (Z-score +2.0), Low Hemoglobin (Z-score -1.5)
    high_risk_patient = {
        'serum_creatinine_zscore': 2.0,
        'hemoglobin_zscore': -1.5,
        'bp_zscore': 1.0
    }
    
    score = scorer.calculate_score(high_risk_patient)
    print(f"Calculated Risk Score: {score}")
    print(f"Assessment: {scorer.assess_risk_level(score)}")
