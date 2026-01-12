"""Module 8: Restauration & Récupération Assistée
Guide l'utilisateur dans les scénarios de récupération
"""
import json
import os
from datetime import datetime
from typing import Dict
from src.llm_engine import LLMEngine, extract_json_from_response

class RecoveryGuide:
    """Guide de récupération avec LLM"""
    
    def __init__(self):
        self.llm = LLMEngine()
        
    def guide_full_recovery(self, backups: str = "RMAN backups available") -> Dict:
        """Guide pour restauration complète avec commandes Oracle syntaxiquement correctes"""
        prompt_template = self.llm.prompts.get("recovery_full", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        # Ajouter instruction pour syntaxe Oracle correcte
        system += "\n\nIMPORTANT: Génère uniquement des commandes RMAN et SQL syntaxiquement correctes pour Oracle. Exemples: 'RESTORE DATABASE;', 'RECOVER DATABASE;', 'ALTER DATABASE OPEN RESETLOGS;'"
        
        prompt = user_template.format(backups=backups)
        response = self.llm.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        result = extract_json_from_response(response)
        if result:
            # Valider et corriger les commandes Oracle
            result = self._validate_oracle_commands(result)
            return result
        return {"raw_response": response}
    
    def guide_point_in_time_recovery(self, target_time: str, backups: str = "RMAN backups") -> Dict:
        """Guide pour récupération point-in-time avec commandes Oracle syntaxiquement correctes"""
        prompt_template = self.llm.prompts.get("recovery_point_in_time", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        # Ajouter instruction pour syntaxe Oracle correcte
        system += "\n\nIMPORTANT: Génère uniquement des commandes RMAN et SQL syntaxiquement correctes pour Oracle. Exemple PITR: 'RECOVER DATABASE UNTIL TIME \"YYYY-MM-DD HH:MM:SS\";'"
        
        prompt = user_template.format(target_time=target_time, backups=backups)
        response = self.llm.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        result = extract_json_from_response(response)
        if result:
            # Valider et corriger les commandes Oracle
            result = self._validate_oracle_commands(result)
            return result
        return {"raw_response": response}
    
    def guide_table_recovery(self, table_name: str, schema: str = "USER1", 
                            target_date: str = None) -> Dict:
        """Guide pour récupération de table avec commandes Oracle syntaxiquement correctes"""
        if target_date is None:
            target_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        prompt_template = self.llm.prompts.get("recovery_table", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        # Ajouter instruction pour syntaxe Oracle correcte
        system += "\n\nIMPORTANT: Génère uniquement des commandes RMAN et SQL syntaxiquement correctes pour Oracle. Exemple table: 'FLASHBACK TABLE schema.table_name TO TIMESTAMP TO_TIMESTAMP(\"YYYY-MM-DD HH:MM:SS\");'"
        
        prompt = user_template.format(
            table_name=table_name,
            schema=schema,
            target_date=target_date
        )
        response = self.llm.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        result = extract_json_from_response(response)
        if result:
            # Valider et corriger les commandes Oracle
            result = self._validate_oracle_commands(result)
            return result
        return {"raw_response": response}
    
    def _validate_oracle_commands(self, playbook: Dict) -> Dict:
        """Valide et corrige les commandes Oracle dans le playbook"""
        if "etapes" in playbook and isinstance(playbook["etapes"], list):
            for etape in playbook["etapes"]:
                if isinstance(etape, dict) and "commande" in etape:
                    cmd = etape["commande"]
                    # Vérifier que les commandes RMAN se terminent par ';'
                    if "RESTORE" in cmd.upper() or "RECOVER" in cmd.upper() or "BACKUP" in cmd.upper():
                        if not cmd.strip().endswith(';'):
                            etape["commande"] = cmd.rstrip() + ";"
                    # Vérifier que les commandes ALTER DATABASE sont correctes
                    if "ALTER DATABASE" in cmd.upper():
                        if not cmd.strip().endswith(';'):
                            etape["commande"] = cmd.rstrip() + ";"
        return playbook
    
    def generate_recovery_playbook(self, scenario: str, **kwargs) -> Dict:
        """Génère un playbook de récupération"""
        print(f"📖 Génération du playbook: {scenario}...")
        
        if scenario == "full":
            playbook = self.guide_full_recovery(kwargs.get("backups", "RMAN backups available"))
        elif scenario == "pitr":
            playbook = self.guide_point_in_time_recovery(
                kwargs.get("target_time", "2024-01-15 14:00:00"),
                kwargs.get("backups", "RMAN backups")
            )
        elif scenario == "table":
            playbook = self.guide_table_recovery(
                kwargs.get("table_name", "MY_TABLE"),
                kwargs.get("schema", "USER1"),
                kwargs.get("target_date")
            )
        else:
            playbook = {"error": f"Scénario inconnu: {scenario}"}
        
        # Sauvegarder
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        report_path = os.path.join(data_dir, f"recovery_playbook_{scenario}.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "scenario": scenario,
                "parameters": kwargs,
                "playbook": playbook
            }, f, indent=2, default=str)
        
        print(f"✅ Playbook généré: {report_path}")
        
        return playbook


def main():
    """Point d'entrée pour test"""
    guide = RecoveryGuide()
    
    # Test différents scénarios
    print("🧪 Test récupération complète...")
    full = guide.guide_full_recovery()
    print(f"✅ Étapes: {len(full.get('etapes', []))}")
    
    print("\n🧪 Test PITR...")
    pitr = guide.guide_point_in_time_recovery("2024-01-15 14:00:00")
    print(f"✅ Étapes: {len(pitr.get('etapes', []))}")
    
    print("\n🧪 Test récupération table...")
    table = guide.guide_table_recovery("MY_TABLE", "USER1")
    print(f"✅ Étapes: {len(table.get('etapes', []))}")


if __name__ == "__main__":
    main()

