"""
Script pour regenerer tous les rapports avec les nouvelles donnees
"""
import os
import sys

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.security_audit import SecurityAudit
from src.query_optimizer import QueryOptimizer
from src.anomaly_detector import AnomalyDetector
from src.data_extractor import OracleDataExtractor

def main():
    print("Regeneration de tous les rapports...")
    print("=" * 60)
    
    # 0. Extraction des données fraîches depuis Oracle
    print("0. Extraction des données fraîches depuis Oracle...")
    try:
        extractor = OracleDataExtractor()
        if extractor.connect():
            extractor.extract_all()
            extractor.disconnect()
            print("   OK Données extraites avec succès.")
        else:
            print("   ⚠️  Utilisation des données existantes (Mode Mock ou erreur connexion).")
    except Exception as e:
        print(f"   ⚠️  Erreur lors de l'extraction: {e}")

    # 1. Regenerer le rapport de securite
    print("\n1. Generation du rapport de securite...")
    try:
        auditor = SecurityAudit()
        security_report = auditor.run_full_audit()
        print(f"   OK Score de securite: {security_report.get('global_score', 'N/A')}/100")
        risk_count = security_report.get('risk_count', {})
        print(f"   OK Risques - Critique: {risk_count.get('critique', 0)}, Haute: {risk_count.get('haute', 0)}, Moyenne: {risk_count.get('moyenne', 0)}")
    except Exception as e:
        print(f"   ERREUR: {e}")
    
    # 2. Regenerer le rapport d'optimisation des requetes
    print("\n2. Generation du rapport d'optimisation des requetes...")
    try:
        optimizer = QueryOptimizer()
        # On limite à 3 requêtes pour économiser l'IA
        query_report = optimizer.analyze_slow_queries(limit=3)
        print(f"   OK {len(query_report)} requetes analysees")
    except Exception as e:
        print(f"   ERREUR: {e}")
    
    # 3. Regenerer le rapport de detection d'anomalies
    print("\n3. Generation du rapport de detection d'anomalies...")
    try:
        detector = AnomalyDetector()
        # On limite à 10 logs pour économiser l'IA
        anomaly_report = detector.analyze_logs(limit=10)
        summary = anomaly_report.get('summary', {})
        print(f"   OK Normal: {summary.get('normal', 0)}")
        print(f"   OK Suspect: {summary.get('suspect', 0)}")
        print(f"   OK Critique: {summary.get('critique', 0)}")
        total_anomalies = summary.get('suspect', 0) + summary.get('critique', 0)
        print(f"   OK Total anomalies: {total_anomalies}")
    except Exception as e:
        print(f"   ERREUR: {e}")
    
    print("\n" + "=" * 60)
    print("Regeneration terminee !")
    print("\nActualisez le Dashboard pour voir les nouvelles metriques.")

if __name__ == "__main__":
    main()
