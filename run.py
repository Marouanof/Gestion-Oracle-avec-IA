#!/usr/bin/env python
"""Script de demarrage rapide pour la plateforme Oracle AI"""
import sys
import os
import subprocess

# On s'assure que le dossier racine est dans le chemin de recherche Python
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# La console Windows (cp1252) ne supporte pas les emojis des messages.
# On force l'encodage UTF-8 pour eviter les UnicodeEncodeError.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except Exception:
        pass


def _base_env():
    """Environnement de lancement pour les sous-processus (UTF-8 requis)."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONPATH"] = os.path.abspath(os.path.dirname(__file__))
    return env

def main():
    """Point d'entrée principal"""
    if len(sys.argv) < 2:
        print("🔷 Oracle AI Platform - Script de démarrage")
        print("\nUsage:")
        print("  python run.py dashboard    # Lancer le dashboard Streamlit")
        print("  python run.py setup        # Initialiser la base RAG")
        print("  python run.py test         # Lancer les tests unitaires")
        print("  python run.py extract      # Extraire les données Oracle")
        print("  python run.py audit        # Lancer l'audit de sécurité")
        print("  python run.py optimize     # Analyser les requêtes lentes")
        print("  python run.py anomalies    # Détecter les anomalies")
        print("  python run.py backup       # Recommander une stratégie backup")
        return
    
    command = sys.argv[1].lower()
    
    # --- LOGIQUE DU DASHBOARD ---
    if command == "dashboard":
        print(" Lancement du dashboard Streamlit...")
        try:
            subprocess.run(
                [sys.executable, "-m", "streamlit", "run", "src/dashboard.py"],
                env=_base_env(),
            )
        except KeyboardInterrupt:
            print("\n Dashboard arrete.")
    
    # --- INITIALISATION RAG ---
    elif command == "setup":
        print("🔧 Initialisation de la base vectorielle RAG...")
        from src.rag_setup import RAGSetup
        rag = RAGSetup()
        rag.setup()
    
    # --- TESTS ---
    elif command == "test":
        print(" Lancement des tests...")
        subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"], env=_base_env())
    
    # --- EXTRACTION ---
    elif command == "extract":
        print("📊 Extraction des données Oracle...")
        from src.data_extractor import OracleDataExtractor
        extractor = OracleDataExtractor()
        if extractor.connect():
            extractor.extract_all()
            extractor.disconnect()
    
    # --- SÉCURITÉ ---
    elif command == "audit":
        print("🔒 Lancement de l'audit de sécurité...")
        from src.security_audit import SecurityAudit
        auditor = SecurityAudit()
        auditor.run_full_audit()
    
    # --- OPTIMISATION ---
    elif command == "optimize":
        print("⚡ Analyse des requêtes lentes...")
        from src.query_optimizer import QueryOptimizer
        optimizer = QueryOptimizer()
        # Note: Assurez-vous que cette méthode existe dans votre classe
        optimizer.load_slow_queries() 
    
    # --- ANOMALIES ---
    elif command == "anomalies":
        print("🔍 Détection des anomalies...")
        from src.anomaly_detector import AnomalyDetector
        detector = AnomalyDetector()
        detector.analyze_logs()
    
    # --- SAUVEGARDE ---
    elif command == "backup":
        print("💾 Recommandation de stratégie backup...")
        from src.backup_recommender import BackupRecommender
        recommender = BackupRecommender()
        # Utilisation de la méthode correcte définie dans votre classe
        recommender.recommend_strategy()
    
    else:
        print(f"❌ Commande inconnue: {command}")

if __name__ == "__main__":
    main()

