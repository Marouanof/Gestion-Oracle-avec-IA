"""Module 6: Détection d'Anomalies & Cybersécurité
Identifie les comportements suspects dans les logs
"""
import json
import os
import time
from typing import Dict, List
from datetime import datetime
from src.llm_engine import LLMEngine
from src.llm_engine import LLMEngine

class AnomalyDetector:
    """Détecteur d'anomalies avec LLM"""
    
    def __init__(self):
        self.llm = LLMEngine()
        
    def load_logs(self, json_path: str = None) -> List[Dict]:
        """Charge les logs d'audit"""
        if json_path is None:
            json_path = os.path.join("data", "synthetic_logs.json")
        
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                elif isinstance(data, dict) and "logs" in data:
                    return data["logs"]
                return []
        return []
    
    def detect_anomaly(self, log_entry: Dict, context: List[Dict] = None) -> Dict:
        """Détecte une anomalie dans un log"""
        result = self.llm.detect_anomaly(log_entry, context)
        return result
    
    def detect_sequence_anomaly(self, logs: List[Dict]) -> Dict:
        """Détecte les anomalies dans une séquence de logs"""
        logs_str = json.dumps(logs[:20], indent=2)  # Limiter pour le prompt
        
        prompt_template = self.llm.prompts.get("anomaly_sequence", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        prompt = user_template.format(logs=logs_str)
        response = self.llm.generate(prompt, system=system)
        
        try:
            return json.loads(response)
        except:
            return {"raw_response": response}
    
    def analyze_logs(self, limit: int = 100) -> Dict:
        """Analyse tous les logs"""
        print("🔍 Analyse des logs d'audit...")
        
        logs = self.load_logs()
        if not logs:
            print("⚠️  Aucun log disponible")
            return {}
        
        logs = logs[:limit]
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "total_logs": len(logs),
            "classifications": [],
            "summary": {
                "normal": 0,
                "suspect": 0,
                "critique": 0
            }
        }
        
        # Analyser chaque log
        for i, log in enumerate(logs):
            if i % 10 == 0:
                print(f"  📊 Analyse {i+1}/{len(logs)}...")
            
            # Petite pause pour éviter le rate limit Groq
            if i > 0:
                time.sleep(1.0)
            
            # Contexte: logs précédents
            context = logs[max(0, i-5):i] if i > 0 else []
            
            try:
                classification = self.detect_anomaly(log, context)
                
                # S'assurer que classification est un dict
                if not isinstance(classification, dict):
                    classification = {"classification": "normal", "justification": "Classification non disponible"}
                
                # Détection automatique d'anomalies basée sur les patterns
                # Si le LLM retourne "normal" mais que le log est suspect, forcer la détection
                if classification.get("classification") == "normal":
                    # Détecter les patterns suspects
                    username = str(log.get("username", "")).upper()
                    action = str(log.get("action", "")).upper()
                    object_name = str(log.get("object", "")).upper()
                    sql_text = str(log.get("sql_text", "")).upper()
                    returncode = log.get("returncode", 0)
                    
                    # Patterns CRITIQUES (priorité haute)
                    # 1. DROP TABLE sur table de production
                    if "DROP TABLE" in sql_text and ("PROD" in object_name or "PROD." in sql_text):
                        classification["classification"] = "critique"
                        classification["justification"] = f"Tentative de DROP TABLE sur table de production: {object_name}"
                        classification["severite"] = 10
                        classification["type_anomalie"] = "DDL_CRITIQUE"
                    # 2. GRANT DBA par un non-administrateur
                    elif "GRANT DBA" in sql_text and username not in ["ADMIN", "SYS", "SYSTEM"]:
                        classification["classification"] = "critique"
                        classification["justification"] = f"Tentative d'escalade de privilèges: GRANT DBA par {username}"
                        classification["severite"] = 9
                        classification["type_anomalie"] = "ESCALADE_PRIVILEGES"
                    # 3. Utilisateurs suspects
                    elif any(suspect in username for suspect in ["ATTACKER", "HACKER", "INTRUDER", "SUSPECT", "MALICIOUS", "UNKNOWN", "SUPER_CRITIQUE"]):
                        classification["classification"] = "critique"
                        classification["justification"] = f"Action détectée par l'utilisateur à haut risque: {username}"
                        classification["severite"] = 9
                        classification["type_anomalie"] = "UTILISATEUR_DANGEREUX"
                    # 4. SQL Injection patterns
                    elif any(pattern in sql_text for pattern in ["' OR '1'='1", "UNION SELECT", "XP_CMDSHELL"]):
                        classification["classification"] = "critique"
                        classification["justification"] = "Pattern de SQL Injection détecté"
                        classification["severite"] = 10
                        classification["type_anomalie"] = "SQL_INJECTION"
                    # 5. Brute Force: Connexions échouées multiples (ORA-01017)
                    elif action == "LOGON" and returncode == 1017:
                        # Vérifier le contexte pour détecter les séquences de connexions échouées
                        if context:
                            recent_failed = sum(1 for c in context[-10:] 
                                               if c.get("action", "").upper() == "LOGON" 
                                               and c.get("returncode") == 1017
                                               and c.get("username") == log.get("username"))
                            if recent_failed >= 3:  # Au moins 3 tentatives récentes
                                classification["classification"] = "critique"
                                classification["justification"] = f"Tentative de Brute Force détectée: {recent_failed + 1} connexions échouées par {username}"
                                classification["severite"] = 9
                                classification["type_anomalie"] = "BRUTE_FORCE"
                            else:
                                classification["classification"] = "suspect"
                                classification["justification"] = f"Connexion échouée (ORA-01017) par {username}"
                                classification["severite"] = 5
                                classification["type_anomalie"] = "CONNEXION_ECHOUEE"
                        else:
                            classification["classification"] = "suspect"
                            classification["justification"] = f"Connexion échouée (ORA-01017) par {username}"
                            classification["severite"] = 5
                            classification["type_anomalie"] = "CONNEXION_ECHOUEE"
                    # Patterns SUSPECTS
                    elif "SYS." in object_name or "DBA_" in object_name:
                        if returncode != 0:  # Accès refusé
                            classification["classification"] = "suspect"
                            classification["justification"] = f"Tentative d'accès à {object_name} refusée"
                            classification["severite"] = 6
                            classification["type_anomalie"] = "ACCES_SENSIBLE"
                    elif action in ["DROP", "ALTER"] and "USER" in object_name:
                        classification["classification"] = "critique"
                        classification["justification"] = f"Tentative de modification critique: {action} {object_name}"
                        classification["severite"] = 8
                        classification["type_anomalie"] = "DDL_CRITIQUE"
                    elif returncode in [904, 1031]:  # Codes d'erreur Oracle suspects (sauf 1017 déjà traité)
                        classification["classification"] = "suspect"
                        classification["justification"] = f"Erreur Oracle suspecte (code {returncode})"
                        classification["severite"] = 5
                        classification["type_anomalie"] = "ERREUR_ORACLE"
                
                classification["log_index"] = i
                classification["log_entry"] = log
                
                results["classifications"].append(classification)
                
                # Mettre à jour le résumé
                class_type = classification.get("classification", "normal")
                if class_type in results["summary"]:
                    results["summary"][class_type] += 1
            except Exception as e:
                # En cas d'erreur, marquer comme normal mais logger
                print(f"⚠️  Erreur lors de l'analyse du log {i}: {e}")
                results["classifications"].append({
                    "log_index": i,
                    "log_entry": log,
                    "classification": "normal",
                    "justification": f"Erreur d'analyse: {str(e)}"
                })
                results["summary"]["normal"] += 1
        
        # Détecter les séquences suspectes
        suspect_logs = [
            c["log_entry"] for c in results["classifications"]
            if c.get("classification") in ["suspect", "critique"]
        ]
        
        if len(suspect_logs) >= 3:
            print("  🔍 Analyse des séquences suspectes...")
            sequence_analysis = self.detect_sequence_anomaly(suspect_logs)
            results["sequence_analysis"] = sequence_analysis
        
        # Sauvegarder
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        report_path = os.path.join(data_dir, "anomaly_detection_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"✅ Analyse terminée:")
        print(f"   Normal: {results['summary']['normal']}")
        print(f"   Suspect: {results['summary']['suspect']}")
        print(f"   Critique: {results['summary']['critique']}")
        print(f"📄 Rapport: {report_path}")
        
        return results


def main():
    """Point d'entrée pour test"""
    detector = AnomalyDetector()
    
    # Test avec un log exemple
    test_log = {
        "timestamp": "2024-01-15 23:45:00",
        "username": "ADMIN",
        "action": "SELECT",
        "object": "SYS.USER$",
        "sql_text": "SELECT * FROM SYS.USER$ WHERE 1=1 OR '1'='1'"
    }
    
    print("🧪 Test de détection...")
    result = detector.detect_anomaly(test_log)
    print(f"✅ Classification: {json.dumps(result, indent=2)}")


if __name__ == "__main__":
    main()

