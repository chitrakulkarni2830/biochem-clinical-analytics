import pandas as pd
import numpy as np

class BioDiagnosticsTransformer:
    """
    Transforms real-world clinical data (CKD dataset) into diagnostic indicators.
    """
    
    def __init__(self, data: pd.DataFrame):
        self.df = data
        self._clean_data()

    def _clean_data(self):
        """
        Cleans typical issues in the CKD dataset (non-numeric strings, missing values).
        """
        cols_to_numeric = ['serum_creatinine', 'hemoglobin', 'age', 'bp', 'bgr']
        for col in cols_to_numeric:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # Drop rows where critical markers are missing for specific analysis
        self.df = self.df.dropna(subset=['serum_creatinine', 'hemoglobin'])

    def normalize_biomarkers(self, columns=['serum_creatinine', 'hemoglobin']):
        """
        Calculates Z-scores for real clinical markers.
        """
        for col in columns:
            if col in self.df.columns:
                mean = self.df[col].mean()
                std = self.df[col].std()
                self.df[f'{col}_zscore'] = (self.df[col] - mean) / std if std != 0 else 0
        return self.df

    def calculate_drift(self, biomarker_col: str, patient_id_col: str = 'patient_id'):
        """
        Note: The CKD dataset is mostly cross-sectional. 
        In a real clinical setting with multiple logs, this would calculate change over time.
        For this demo, we simulate longitudinal logs by grouping similar demographics if needed,
        but typically we'd use 'measurement_date' which we'll assume is available in production.
        """
        # (Implementation remains same as previous version but adapted for real columns)
        if 'measurement_date' in self.df.columns:
            self.df = self.df.sort_values(by=[patient_id_col, 'measurement_date'])
            self.df[f'{biomarker_col}_drift'] = self.df.groupby(patient_id_col)[biomarker_col].diff()
        return self.df

if __name__ == "__main__":
    import os
    data_path = os.path.join(os.path.dirname(__file__), '../data/processed_ckd_data.csv')
    if os.path.exists(data_path):
        df_real = pd.read_csv(data_path)
        transformer = BioDiagnosticsTransformer(df_real)
        df_transformed = transformer.normalize_biomarkers()
        
        print("--- Real Data Transformations (CKD Snippet) ---")
        print(df_transformed[['patient_id', 'serum_creatinine', 'serum_creatinine_zscore', 'hemoglobin', 'diagnosis']].head())
