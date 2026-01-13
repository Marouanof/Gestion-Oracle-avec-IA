import sys
import os

# Ajouter la racine du projet au PYTHONPATH pour permettre l'import de `src`
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.backup_recommender import BackupRecommender


if __name__ == '__main__':
    br = BackupRecommender()
    # Exemple de test
    res = br.recommend_strategy(rpo='1h', rto='4h', budget='standard', criticality='medium')
    import json
    print("=== RESULT ===")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    # Afficher la réponse brute si présente
    if 'raw_response' in res:
        print('\n=== RAW RESPONSE ===')
        print(res['raw_response'])
    if 'parse_error' in res:
        print('\n=== PARSE ERROR ===')
        print(res['parse_error'])
