"""Module 3: Intégration LLM & Prompt Engineering Hub
Interface centralisée pour tous les prompts et appels LLM
"""
import yaml
import os
import json
import time
import re
from typing import Dict, Optional, List
from src.config import Config
from src.rag_setup import RAGSetup

def extract_json_from_response(response: str) -> Optional[Dict]:
    """
    Extrait le JSON d'une réponse LLM qui peut contenir du texte avant/après.
    Utilise des expressions régulières pour trouver le bloc JSON {...}
    """
    if not response or not isinstance(response, str):
        return None
    
    # Nettoyer la réponse
    response = response.strip()
    
    # Essayer d'abord un parse direct
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        pass
    
    # Chercher un bloc JSON avec regex (gère les accolades imbriquées)
    # Pattern pour trouver {...} même avec des accolades imbriquées
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_pattern, response, re.DOTALL)
    
    # Essayer chaque match trouvé
    for match in matches:
        try:
            # Nettoyer le match (enlever markdown code blocks si présents)
            cleaned = match.strip()
            if cleaned.startswith('```'):
                # Enlever ```json ou ``` au début/fin
                cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned, flags=re.IGNORECASE)
                cleaned = re.sub(r'\s*```$', '', cleaned)
            
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue
    
    # Si aucun JSON valide trouvé, chercher avec une approche plus permissive
    # Chercher entre les premières { et dernières }
    first_brace = response.find('{')
    last_brace = response.rfind('}')
    
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        try:
            json_str = response[first_brace:last_brace + 1]
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    
    return None


class LLMEngine:
    """Moteur LLM centralisé avec support multi-provider"""
    
    def __init__(self):
        self.config = Config()
        self.provider = self.config.LLM_PROVIDER.lower()
        self.rag = RAGSetup()
        self.prompts = self._load_prompts()
        self.cache_path = os.path.join("data", "llm_cache.json")
        self.cache = self._load_cache()
        self._initialize_provider()
        
    def _load_cache(self) -> Dict:
        """Charge le cache depuis le fichier"""
        if os.path.exists(self.cache_path):
            try:
                with open(self.cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_cache(self):
        """Sauvegarde le cache dans le fichier"""
        try:
            # Créer le dossier data s'il n'existe pas
            os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
            with open(self.cache_path, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Erreur sauvegarde cache: {e}")

    def _get_cache_key(self, prompt: str, system: str = None) -> str:
        """Génère une clé unique pour le cache"""
        import hashlib
        key_str = f"{system or ''}|{prompt}"
        return hashlib.md5(key_str.encode('utf-8')).hexdigest()

    def _load_prompts(self) -> Dict:
        """Charge les prompts depuis prompts.yaml"""
        prompts_path = os.path.join("data", "prompts.yaml")
        if os.path.exists(prompts_path):
            with open(prompts_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def _initialize_provider(self):
        """Initialise le provider LLM"""
        if self.provider == "groq":
            try:
                from groq import Groq
                self.groq_keys = getattr(self.config, 'GROQ_API_KEYS', [self.config.GROQ_API_KEY])
                self.current_groq_key_index = 0
                
                if not self.groq_keys or not self.groq_keys[0]:
                    print("⚠️  GROQ_API_KEY non définie, utilisation du mode mock")
                    self.provider = "mock"
                else:
                    self.groq_client = Groq(api_key=self.groq_keys[self.current_groq_key_index])
                    print(f"✅ Provider Groq initialisé ({len(self.groq_keys)} clés disponibles)")
            except ImportError:
                print("⚠️  Groq non installé, utilisation du mode mock")
                self.provider = "mock"
            except Exception as e:
                print(f"⚠️  Erreur Groq: {e}, utilisation du mode mock")
                self.provider = "mock"
        elif self.provider == "ollama":
            try:
                import ollama
                self.ollama_client = ollama
                print("✅ Provider Ollama initialisé")
            except ImportError:
                print("⚠️  Ollama non installé, utilisation du mode mock")
                self.provider = "mock"
        elif self.provider == "openai":
            try:
                from openai import OpenAI
                self.openai_client = OpenAI(api_key=self.config.OPENAI_API_KEY)
                print("✅ Provider OpenAI initialisé")
            except Exception as e:
                print(f"⚠️  Erreur OpenAI: {e}, utilisation du mode mock")
                self.provider = "mock"
        elif self.provider == "claude":
            try:
                from anthropic import Anthropic
                self.claude_client = Anthropic(api_key=self.config.ANTHROPIC_API_KEY)
                print("✅ Provider Claude initialisé")
            except Exception as e:
                print(f"⚠️  Erreur Claude: {e}, utilisation du mode mock")
                self.provider = "mock"
        else:
            print("⚠️  Provider non reconnu, utilisation du mode mock")
            self.provider = "mock"
    
    def _call_groq(self, prompt: str, system: str = None) -> str:
        """Appel Groq API avec gestion de l'erreur 429 (Rate Limit), rotation de clés et retry"""
        max_retries = 3
        retry_delay = 2  # secondes
        
        for attempt in range(max_retries):
            try:
                messages = []
                if system:
                    messages.append({"role": "system", "content": system})
                messages.append({"role": "user", "content": prompt})
                
                response = self.groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content
            except Exception as e:
                error_str = str(e)
                # Détecter l'erreur 429 (Rate Limit)
                if "429" in error_str or "rate_limit" in error_str.lower() or "Rate limit" in error_str:
                    # Tenter de changer de clé si possible
                    if len(self.groq_keys) > 1:
                        self.current_groq_key_index = (self.current_groq_key_index + 1) % len(self.groq_keys)
                        from groq import Groq
                        self.groq_client = Groq(api_key=self.groq_keys[self.current_groq_key_index])
                        print(f"🔄 Rotation de clé Groq (Clé #{self.current_groq_key_index + 1}) suite à un Rate Limit")
                        time.sleep(1) # Petit délai de sécurité
                        continue
                        
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (attempt + 1)
                        print(f"⚠️  Rate limit Groq, attente de {wait_time}s avant nouvel essai ({attempt + 1}/{max_retries})...")
                        time.sleep(wait_time)
                        continue
                    else:
                        raise Exception("⚠️ L'IA est temporairement saturée. Veuillez réessayer dans quelques minutes.")
                
                print(f"❌ Erreur Groq: {e}")
                return self._mock_response(prompt)
        
        return self._mock_response(prompt)
    
    def _call_ollama(self, prompt: str, system: str = None) -> str:
        """Appel Ollama"""
        try:
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            
            response = self.ollama_client.chat(
                model=self.config.OLLAMA_MODEL,
                messages=messages
            )
            return response['message']['content']
        except Exception as e:
            print(f"❌ Erreur Ollama: {e}")
            return self._mock_response(prompt)
    
    def _call_openai(self, prompt: str, system: str = None) -> str:
        """Appel OpenAI"""
        try:
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ Erreur OpenAI: {e}")
            return self._mock_response(prompt)
    
    def _call_claude(self, prompt: str, system: str = None) -> str:
        """Appel Claude"""
        try:
            messages = [{"role": "user", "content": prompt}]
            
            response = self.claude_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                system=system or "",
                messages=messages
            )
            return response.content[0].text
        except Exception as e:
            print(f"❌ Erreur Claude: {e}")
            return self._mock_response(prompt)
    
    def _mock_response(self, prompt: str) -> str:
        """Réponse mock pour tests sans LLM"""
        if "security" in prompt.lower() or "sécurité" in prompt.lower():
            return json.dumps({
                "score_securite": 75,
                "risques": [
                    {"type": "Privilèges excessifs", "severite": "haute", "description": "Utilisateur avec DBA role"}
                ],
                "recommandations": ["Réduire les privilèges", "Activer l'audit"]
            }, indent=2)
        elif "optimize" in prompt.lower() or "optimisation" in prompt.lower():
            return json.dumps({
                "explication": "La requête effectue un full table scan",
                "points_couteux": [{"operation": "TABLE ACCESS FULL", "cout": "1000", "raison": "Pas d'index"}],
                "optimisations": [{"type": "index", "description": "Créer un index sur la colonne WHERE"}]
            }, indent=2)
        else:
            return "Réponse mock - Configurez un provider LLM pour des réponses réelles"
    
    def generate(self, prompt: str, context: Optional[str] = None, 
                 model: Optional[str] = None, system: Optional[str] = None, retries: int = 3) -> str:
        """Génère une réponse LLM avec retry, gestion d'erreurs et CACHE"""
        # Ajouter le contexte RAG si disponible
        if context is None:
            contexts = self.rag.retrieve_context(prompt, n_results=3)
            if contexts:
                context = "\n\n".join([ctx["content"] for ctx in contexts])
        
        if context:
            prompt = f"{prompt}\n\nContexte:\n{context}"
        
        # Vérifier le cache
        cache_key = self._get_cache_key(prompt, system)
        if cache_key in self.cache:
            # print(f"🚀 [Cache] Utilisation de la réponse en cache")
            return self.cache[cache_key]
        
        for attempt in range(retries):
            try:
                response = ""
                if self.provider == "groq":
                    response = self._call_groq(prompt, system=system)
                elif self.provider == "ollama":
                    response = self._call_ollama(prompt, system=system)
                elif self.provider == "openai":
                    response = self._call_openai(prompt, system=system)
                elif self.provider == "claude":
                    response = self._call_claude(prompt, system=system)
                else:
                    response = self._mock_response(prompt)
                
                # Sauvegarder dans le cache si la réponse n'est pas un mock d'erreur ou un message d'erreur
                if response and "Réponse mock" not in response and "temporairement saturée" not in response:
                    self.cache[cache_key] = response
                    self._save_cache()
                
                return response
            except Exception as e:
                error_str = str(e)
                # Si c'est une erreur 429 (Rate Limit), la propager directement
                if "⚠️ L'IA est temporairement saturée" in error_str:
                    raise e
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Backoff exponentiel
                    continue
                else:
                    print(f"❌ Erreur après {retries} tentatives: {e}")
                    return self._mock_response(prompt)
    
    def analyze_query(self, sql_query: str, plan: str) -> Dict:
        """Analyse une requête SQL et son plan d'exécution"""
        prompt_template = self.prompts.get("query_explain_plan", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        prompt = user_template.format(plan=plan, sql_query=sql_query)
        
        response = self.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        parsed = extract_json_from_response(response)
        if parsed:
            return parsed
        return {"raw_response": response}
    
    def assess_security(self, config: Dict) -> Dict:
        """Évalue la sécurité d'une configuration Oracle"""
        # Analyser les utilisateurs
        users_config = json.dumps(config.get("users", []), indent=2)
        prompt_template = self.prompts.get("security_audit_users", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        prompt = user_template.format(config=users_config)
        response = self.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        parsed = extract_json_from_response(response)
        if parsed:
            return parsed
        return {"raw_response": response, "score_securite": 50}
    
    def detect_anomaly(self, log_entry: Dict, context: Optional[List[Dict]] = None) -> Dict:
        """Détecte les anomalies dans un log d'audit"""
        log_str = json.dumps(log_entry, indent=2)
        context_str = json.dumps(context, indent=2) if context else "Aucun contexte"
        
        prompt_template = self.prompts.get("anomaly_detect", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        prompt = user_template.format(log_entry=log_str, context=context_str)
        response = self.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        parsed = extract_json_from_response(response)
        if parsed:
            return parsed
        return {"raw_response": response, "classification": "normal"}
    
    def optimize_query(self, sql_query: str, plan: str) -> Dict:
        """Propose des optimisations pour une requête"""
        prompt_template = self.prompts.get("query_optimize", {})
        system = prompt_template.get("system", "")
        user_template = prompt_template.get("user", "")
        
        prompt = user_template.format(sql_query=sql_query, plan=plan)
        response = self.generate(prompt, system=system)
        
        # Utiliser la fonction robuste d'extraction JSON
        parsed = extract_json_from_response(response)
        if parsed:
            return parsed
        return {"raw_response": response}


def main():
    """Point d'entrée pour test"""
    engine = LLMEngine()
    
    # Test simple
    print("🧪 Test LLM Engine...")
    response = engine.generate("Explique ce plan d'exécution en termes simples")
    print(f"✅ Réponse: {response[:200]}...")


if __name__ == "__main__":
    main()

