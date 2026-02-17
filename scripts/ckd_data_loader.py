import pandas as pd
import requests
import os

def download_ckd_dataset():
    """
    Downloads a real Chronic Kidney Disease dataset from GitHub.
    This dataset contains creatinine, hemoglobin, and clinical status.
    """
    # Using a reliable raw URL discovered via search
    url = "https://raw.githubusercontent.com/vamshikrishnajr/chronic-kidney-disease-diagnosis/master/kidney_disease.csv"
    output_path = os.path.join(os.path.dirname(__file__), '../data/kidney_disease.csv')
    
    print("Downloading Chronic Kidney Disease dataset...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
            
        print(f"Dataset downloaded successfully to {output_path}")
        return output_path
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return None

def preprocess_ckd_data(file_path):
    """
    Basic preprocessing to align with our framework columns.
    """
    df = pd.read_csv(file_path)
    
    # Mapping columns to our framework naming convention where possible
    # original: 'hemo' (hemoglobin), 'sc' (serum creatinine)
    df = df.rename(columns={
        'id': 'patient_id',
        'hemo': 'hemoglobin',
        'sc': 'serum_creatinine',
        'pcv': 'packed_cell_volume',
        'classification': 'diagnosis'
    })
    
    # Save processed version
    processed_path = os.path.join(os.path.dirname(__file__), '../data/processed_ckd_data.csv')
    df.to_csv(processed_path, index=False)
    print(f"Processed data saved to {processed_path}")
    return df

if __name__ == "__main__":
    path = download_ckd_dataset()
    if path:
        preprocess_ckd_data(path)
