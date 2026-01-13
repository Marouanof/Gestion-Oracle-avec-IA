"""Module 7: Plans de Sauvegarde Intelligents
Crée des stratégies de sauvegarde optimales avec LLM
"""
import json
import os
import re
from datetime import datetime
from typing import Dict
from src.llm_engine import LLMEngine, extract_json_from_response

class BackupRecommender:
    """Recommandateur de stratégies de sauvegarde"""
    
    def __init__(self):
        self.llm = LLMEngine()
        
    def recommend_strategy(self, rpo: str = "24h", rto: str = "4h", 
                          budget: str = "standard", db_size: str = "medium",
                          txn_volume: str = "medium", criticality: str = "high") -> Dict:
        """Recommandation de stratégie de sauvegarde avec validation RPO/RTO/Budget"""
        
        # Validation réaliste RPO/RTO selon le budget
        # Si budget est 'low', on ne peut pas promettre un RTO de 30min
        if budget == "low":
            # Convertir RTO en minutes pour validation
            rto_minutes = self._parse_time_to_minutes(rto)
            if rto_minutes < 60:  # Moins d'1h
                # Ajuster le RTO à minimum 1h pour budget low
                rto = "1h"
                print(f"⚠️  Budget 'low' incompatible avec RTO < 1h. RTO ajusté à 1h minimum.")
        
        # Ajuster la recommandation selon les contraintes réalistes
        adjusted_rpo = rpo
        adjusted_rto = rto
        
        prompt_template = self.llm.prompts.get("backup_recommend", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        # Ajouter une instruction pour des recommandations réalistes
        system += "\n\nIMPORTANT: Sois réaliste selon le budget. Budget 'low' = sauvegardes incrémentales, RTO minimum 1h. Budget 'high' = sauvegardes complètes fréquentes, RTO 30min possible."
        
        # Remplacer uniquement les placeholders connus. Eviter str.format() qui
        # interprète les accolades présentes dans les exemples JSON du template
        prompt = user_template
        replacements = {
            "{rpo}": adjusted_rpo,
            "{rto}": adjusted_rto,
            "{budget}": budget,
            "{db_size}": db_size,
            "{txn_volume}": txn_volume,
            "{criticality}": criticality,
        }
        for k, v in replacements.items():
            prompt = prompt.replace(k, str(v))
        
        response = self.llm.generate(prompt, system=system)

        # Utiliser la fonction robuste d'extraction JSON avec gestion d'erreur
        try:
            result = extract_json_from_response(response)
        except Exception as e:
            # Ne pas lever l'exception: retourner la réponse brute et l'erreur
            result = {"raw_response": response, "parse_error": str(e)}

        if not result:
            result = {"raw_response": response}
        
        # Post-traitement: valider et ajuster la stratégie selon le budget
        # S'assurer que result est un dict et préremplir les champs attendus
        if not isinstance(result, dict):
            result = {"raw_response": str(result)}

        # Champs par défaut pour éviter les KeyError dans le dashboard
        defaults = {
            "type_sauvegarde": "N/A",
            "frequence": "N/A",
            "retention_jours": "N/A",
            "emplacement": "N/A",
            "cout_estime": "N/A"
        }
        for k, v in defaults.items():
            result.setdefault(k, v)

        # Si budget low et type_sauvegarde est "complete" avec fréquence élevée, suggérer incrémental
        try:
            if budget == "low" and result.get("type_sauvegarde") == "complete":
                if self._parse_frequency_to_hours(result.get("frequence", "")) < 24:
                    result["type_sauvegarde"] = "incrementale"
                    result["frequence"] = "daily"
                    result["note"] = "Ajusté à incrémental pour budget 'low'"
        except Exception:
            # Ignorer les erreurs de post-traitement et laisser les valeurs par défaut
            pass

        # Générer le script RMAN si possible (si type_sauvegarde valide)
        try:
            if result.get("type_sauvegarde") and result.get("type_sauvegarde") != "N/A":
                result["rman_script"] = self._generate_rman_script(result)
        except Exception:
            # Ne pas planter si génération échoue
            result.setdefault("rman_script", "")
        
        return result
    
    def _parse_time_to_minutes(self, time_str: str) -> int:
        """Convertit une chaîne de temps (ex: '30min', '1h', '4h') en minutes"""
        time_str = time_str.lower().strip()
        if "min" in time_str:
            return int(re.search(r'\d+', time_str).group())
        elif "h" in time_str:
            hours = int(re.search(r'\d+', time_str).group())
            return hours * 60
        elif "d" in time_str:
            days = int(re.search(r'\d+', time_str).group())
            return days * 24 * 60
        return 60  # Par défaut 1h
    
    def _parse_frequency_to_hours(self, freq_str: str) -> int:
        """Convertit une fréquence (ex: 'hourly', 'daily', 'weekly') en heures"""
        freq_str = freq_str.lower().strip()
        if "hour" in freq_str or "horaire" in freq_str:
            return 1
        elif "day" in freq_str or "quotidien" in freq_str:
            return 24
        elif "week" in freq_str or "hebdo" in freq_str:
            return 168
        return 24  # Par défaut daily
    
    def _generate_rman_script(self, strategy: Dict) -> str:
        """Génère un script RMAN basé sur la stratégie"""
        script_lines = [
            "# Script RMAN généré automatiquement",
            "# Stratégie: " + strategy.get("type_sauvegarde", "complete"),
            "# Fréquence: " + strategy.get("frequence", "daily"),
            "",
            "CONFIGURE RETENTION POLICY TO RECOVERY WINDOW OF " + str(strategy.get("retention_jours", 30)) + " DAYS;",
            "",
            "RUN {"
        ]
        
        backup_type = strategy.get("type_sauvegarde", "complete")
        frequency = strategy.get("frequence", "daily")
        
        if backup_type == "complete":
            script_lines.append("  BACKUP DATABASE PLUS ARCHIVELOG;")
        elif backup_type == "incrementale":
            script_lines.append("  BACKUP INCREMENTAL LEVEL 1 DATABASE PLUS ARCHIVELOG;")
        elif backup_type == "differentielle":
            script_lines.append("  BACKUP INCREMENTAL LEVEL 1 CUMULATIVE DATABASE PLUS ARCHIVELOG;")
        else:
            script_lines.append("  BACKUP DATABASE PLUS ARCHIVELOG;")
        
        script_lines.extend([
            "  DELETE OBSOLETE;",
            "}"
        ])
        
        return "\n".join(script_lines)
    
    def _generate_rman_script_from_playbook(self, playbook: Dict) -> str:
        """Génère un script RMAN complet depuis un playbook de récupération"""
        script_lines = [
            "# Script RMAN de récupération généré automatiquement",
            "# Basé sur le playbook de récupération",
            ""
        ]
        
        if "etapes" in playbook and isinstance(playbook["etapes"], list):
            for etape in playbook["etapes"]:
                if isinstance(etape, dict) and etape.get("commande"):
                    cmd = etape["commande"]
                    # Extraire uniquement les commandes RMAN
                    if "RESTORE" in cmd.upper() or "RECOVER" in cmd.upper() or "BACKUP" in cmd.upper() or "RUN" in cmd.upper():
                        script_lines.append(cmd)
                        script_lines.append("")
        
        return "\n".join(script_lines) if len(script_lines) > 3 else None
    
    def generate_backup_plan(self, user_inputs: Dict = None) -> Dict:
        """Génère un plan de sauvegarde complet"""
        if user_inputs is None:
            # Valeurs par défaut
            user_inputs = {
                "rpo": "24h",
                "rto": "4h",
                "budget": "standard",
                "db_size": "medium",
                "txn_volume": "medium",
                "criticality": "high"
            }
        
        print("💾 Génération de la stratégie de sauvegarde...")
        
        strategy = self.recommend_strategy(**user_inputs)
        
        # Sauvegarder
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        report_path = os.path.join(data_dir, "backup_strategy.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "user_inputs": user_inputs,
                "strategy": strategy
            }, f, indent=2, default=str)
        
        # Sauvegarder le script RMAN
        if "rman_script" in strategy:
            script_path = os.path.join(data_dir, "backup_rman_script.rman")
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(strategy["rman_script"])
            print(f"📜 Script RMAN: {script_path}")
        
        print(f"✅ Stratégie générée")
        print(f"📄 Rapport: {report_path}")
        
        return strategy


def main():
    """Point d'entrée pour test"""
    recommender = BackupRecommender()
    
    # Test avec différents scénarios
    scenarios = [
        {
            "name": "Critique 24/7",
            "rpo": "1h",
            "rto": "30min",
            "budget": "high",
            "criticality": "critical"
        },
        {
            "name": "Production standard",
            "rpo": "24h",
            "rto": "4h",
            "budget": "standard",
            "criticality": "high"
        }
    ]
    
    for scenario in scenarios:
        print(f"\n📊 Scénario: {scenario['name']}")
        strategy = recommender.recommend_strategy(**{k: v for k, v in scenario.items() if k != "name"})
        print(f"Type: {strategy.get('type_sauvegarde', 'N/A')}")
        print(f"Fréquence: {strategy.get('frequence', 'N/A')}")


if __name__ == "__main__":
    main()

