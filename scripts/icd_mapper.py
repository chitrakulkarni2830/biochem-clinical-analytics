def map_diagnosis_to_icd(diagnosis_label):
    """
    Maps simplified diagnosis strings (from the dataset) to real ICD-10 codes.
    """
    mapping = {
        'ckd': 'N18.9',      # Chronic Kidney Disease, unspecified
        'notckd': 'Z00.00',  # General adult medical examination
        'diabetes': 'E11.9'  # Type 2 diabetes mellitus without complications
    }
    
    # Cleaning label (sometimes has whitespace or typos in the dataset)
    clean_label = str(diagnosis_label).strip().lower().replace('\t', '')
    
    return mapping.get(clean_label, 'R69') # R69 = Illness, unspecified

if __name__ == "__main__":
    example_diagnoses = ['ckd', 'notckd', 'ckd\t', 'unknown']
    for d in example_diagnoses:
        print(f"Label: '{d}' -> ICD-10: {map_diagnosis_to_icd(d)}")
