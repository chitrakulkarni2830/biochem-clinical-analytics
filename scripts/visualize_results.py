import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_visualizations():
    print("Generating biological visualization plots...")
    
    # Paths
    base_dir = os.path.dirname(__file__)
    data_path = os.path.join(base_dir, '../outcomes/clinical_risk_report.csv')
    out_dir = os.path.join(base_dir, '../outcomes/plots/')
    
    if not os.path.exists(data_path):
        print("Data source not found. Run generate_report.py first.")
        return

    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(data_path)

    # Set aesthetics
    sns.set_theme(style="whitegrid", palette="muted")
    plt.rcParams['figure.figsize'] = (10, 6)

    # Plot 1: Risk Score Distribution
    plt.figure()
    sns.histplot(df['risk_score'], bins=20, kde=True, color='teal')
    plt.title('Distribution of Patient Risk Scores', fontsize=15)
    plt.xlabel('Diagnostic Risk Score (0-100)')
    plt.ylabel('Patient Count')
    plt.savefig(os.path.join(out_dir, 'risk_distribution.png'), dpi=300)
    print("Saved: risk_distribution.png")

    # Plot 2: Creatinine vs Risk Score (Correlation)
    plt.figure()
    sns.scatterplot(data=df, x='serum_creatinine', y='risk_score', hue='risk_level', palette='viridis', alpha=0.7)
    plt.title('Biochemical Correlation: Creatinine vs Risk Score', fontsize=15)
    plt.xlabel('Serum Creatinine (mg/dL)')
    plt.ylabel('Risk Score')
    # Limit X axis for better view if there are outliers
    if df['serum_creatinine'].max() > 10:
        plt.xlim(0, 15)
    plt.savefig(os.path.join(out_dir, 'creatinine_correlation.png'), dpi=300)
    print("Saved: creatinine_correlation.png")

    # Plot 3: Risk Score by Diagnosis (Boxplot)
    plt.figure()
    sns.boxplot(data=df, x='icd_code', y='risk_score', hue='icd_code', palette='Set2')
    plt.title('Risk Score Variation by ICD-10 Diagnosis', fontsize=15)
    plt.xlabel('ICD-10 Code')
    plt.ylabel('Risk Score')
    plt.savefig(os.path.join(out_dir, 'diagnosis_risk_analysis.png'), dpi=300)
    print("Saved: diagnosis_risk_analysis.png")

if __name__ == "__main__":
    create_visualizations()
