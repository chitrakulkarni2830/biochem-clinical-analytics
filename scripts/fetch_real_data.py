import requests
import json
import os

def fetch_compound_data(compound_name):
    """
    Fetches molecular weight and other properties from PubChem API.
    """
    print(f"Fetching data for {compound_name} from PubChem...")
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{compound_name}/property/MolecularWeight,MolecularFormula,InChIKey/JSON"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        properties = data['PropertyTable']['Properties'][0]
        return properties
    except Exception as e:
        print(f"Error fetching data for {compound_name}: {e}")
        return None

if __name__ == "__main__":
    biomarkers = ["Glucose", "Creatinine", "Cholesterol"] # CRP is a protein better suited for UniProt
    results = []
    
    for marker in biomarkers:
        data = fetch_compound_data(marker)
        if data:
            results.append(data)
    
    # Save to data directory
    output_path = os.path.join(os.path.dirname(__file__), '../data/biomarker_metadata.json')
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"Saved molecular metadata to {output_path}")
