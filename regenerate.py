# -*- coding: utf-8 -*-
import sys
import io
import os

# Configurer stdout pour UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, '.')

from src.security_audit import SecurityAudit
from src.query_optimizer import QueryOptimizer
from src.anomaly_detector import AnomalyDetector

print("Regeneration des rapports...")
print("=" * 60)

# 1. Rapport de securite
print("\n1. Rapport de securite...")
try:
    auditor = SecurityAudit()
    security_report = auditor.run_full_audit()
    print(f"   Score: {security_report.get('global_score', 'N/A')}/100")
    risk_count = security_report.get('risk_count', {})
    print(f"   Risques - C:{risk_count.get('critique', 0)}, H:{risk_count.get('haute', 0)}, M:{risk_count.get('moyenne', 0)}")
except Exception as e:
    print(f"   ERREUR: {e}")

# 2. Rapport d'optimisation
print("\n2. Rapport d'optimisation...")
try:
    optimizer = QueryOptimizer()
    query_report = optimizer.analyze_slow_queries(limit=10)
    print(f"   {len(query_report)} requetes analysees")
except Exception as e:
    print(f"   ERREUR: {e}")

# 3. Rapport d'anomalies
print("\n3. Rapport d'anomalies...")
try:
    detector = AnomalyDetector()
    anomaly_report = detector.analyze_logs(limit=100)
    summary = anomaly_report.get('summary', {})
    print(f"   Normal: {summary.get('normal', 0)}")
    print(f"   Suspect: {summary.get('suspect', 0)}")
    print(f"   Critique: {summary.get('critique', 0)}")
    total = summary.get('suspect', 0) + summary.get('critique', 0)
    print(f"   Total anomalies: {total}")
except Exception as e:
    print(f"   ERREUR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Termine ! Actualisez le Dashboard.")
