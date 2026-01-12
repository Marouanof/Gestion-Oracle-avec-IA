"""
Script simple pour regenerer tous les rapports
"""
import os
import sys
import io

# Forcer UTF-8 pour stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Ajouter le repertoire parent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.security_audit import SecurityAudit
from src.query_optimizer import QueryOptimizer
from src.anomaly_detector import AnomalyDetector

def main():
    print("Regeneration de tous les rapports...")
    print("=" * 60)
    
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
        import traceback
        traceback.print_exc()
    
    # 2. Regenerer le rapport d'optimisation des requetes
    print("\n2. Generation du rapport d'optimisation des requetes...")
    try:
        optimizer = QueryOptimizer()
        query_report = optimizer.analyze_slow_queries(limit=10)
        print(f"   OK {len(query_report)} requetes analysees")
    except Exception as e:
        print(f"   ERREUR: {e}")
        import traceback
        traceback.print_exc()
    
    # 3. Regenerer le rapport de detection d'anomalies
    print("\n3. Generation du rapport de detection d'anomalies...")
    try:
        detector = AnomalyDetector()
        anomaly_report = detector.analyze_logs(limit=100)
        summary = anomaly_report.get('summary', {})
        print(f"   OK Normal: {summary.get('normal', 0)}")
        print(f"   OK Suspect: {summary.get('suspect', 0)}")
        print(f"   OK Critique: {summary.get('critique', 0)}")
        total_anomalies = summary.get('suspect', 0) + summary.get('critique', 0)
        print(f"   OK Total anomalies: {total_anomalies}")
    except Exception as e:
        print(f"   ERREUR: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Regeneration terminee !")
    print("\nActualisez le Dashboard pour voir les nouvelles metriques.")

if __name__ == "__main__":
    main()
