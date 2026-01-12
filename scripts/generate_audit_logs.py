"""Script pour générer audit_logs.csv depuis synthetic_logs.json"""
import json
import pandas as pd
import os
import sys

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def main():
    """Génère audit_logs.csv depuis synthetic_logs.json"""
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    json_path = os.path.join(data_dir, 'synthetic_logs.json')
    csv_path = os.path.join(data_dir, 'audit_logs.csv')
    
    if not os.path.exists(json_path):
        print(f"❌ Fichier {json_path} non trouvé")
        return
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    logs = data.get('logs', [])
    if not logs:
        print("❌ Aucun log trouvé dans synthetic_logs.json")
        return
    
    df = pd.DataFrame(logs)
    df.to_csv(csv_path, index=False, encoding='utf-8')
    
    print(f"✅ {len(df)} logs convertis en CSV")
    print(f"📄 Fichier créé: {csv_path}")

if __name__ == "__main__":
    main()

