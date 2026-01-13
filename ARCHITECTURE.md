# Architecture du Projet - Oracle AI Platform

## Vue d'Ensemble
Plateforme modulaire basée sur Python intégrant l'IA (LLM + RAG) pour l'administration avancée de bases de données Oracle.

### Schéma d'Architecture
```mermaid
graph TD
    User[Utilisateur] --> Frontend[Frontend Streamlit]
    Frontend --> Dashboard[Dashboard.py]
    
    subgraph "Core Modules"
        Dashboard --> Sec[Module 4: Sécurité]
        Dashboard --> Perf[Module 5: Performance]
        Dashboard --> Anom[Module 6: Anomalies]
        Dashboard --> Backup[Module 7: Sauvegardes]
        Dashboard --> Recov[Module 8: Restauration]
    end
    
    subgraph "AI Engine"
        LLM[LLM Engine] --> RAG[RAG Setup]
        RAG --> Chroma[ChromaDB]
        LLM --> Prompts[Prompts.yaml]
    end
    
    subgraph "Data Layer"
        Ext[Module 1: Data Extractor] --> Oracle[(Oracle DB)]
        Ext --> Files[Fichiers CSV/JSON]
        Files --> Sec
        Files --> Perf
        Files --> Anom
    end
    
    Sec & Perf & Anom & Backup & Recov --> LLM
```

## Description des Modules

### 1. Extraction & Données (`data_extractor.py`)
- **Rôle**: Interface avec Oracle via `cx_Oracle`.
- **Flux**: Extraction table AUD$, vues V$, métriques -> Stockage local JSON/CSV.
- **Normalisation**: Les données brutes sont transformées en format structuré pour l'analyse.

### 2. RAG & Vector DB (`rag_setup.py`)
- **Techno**: ChromaDB (local).
- **Contenu**: Indexation de documentation Oracle, guides de tuning, patterns de sécurité.
- **Fonction**: `retrieve_context(query)` fournit le contexte technique pertinent au LLM.

### 3. LLM Engine (`llm_engine.py`)
- **Rôle**: Orchestrateur des appels IA.
- **Providers supportés**: Groq (Llama 3), OpenAI, Ollama.
- **Gestionnaire**: Prompt Hub centralisé (`prompts.yaml`) + Cache de réponses (`llm_cache.json`).

### 4. Audit de Sécurité (`security_audit.py`)
- **Entrée**: Configuration utilisateurs, rôles, privilèges.
- **Traitement**: Analyse LLM avec règles métier (moindre privilège, politique mot de passe).
- **Sortie**: Score /100, liste des risques critiques.

### 5. Optimisation Requêtes (`query_optimizer.py`)
- **Entrée**: Plans d'exécution (EXPLAIN PLAN), statistiques V$SQL.
- **Traitement**: Analyse séquentielle des opérations coûteuses (Full Table Scan, Cartesian Join).
- **Sortie**: Recommandations concrètes (Index, Hints, Réécriture).

### 6. Détection Anomalies (`anomaly_detector.py`)
- **Entrée**: Logs d'audit (réels ou synthétiques).
- **Traitement**: Analyse sémantique et comportementale par LLM.
- **Sortie**: Classification (Normal/Suspect/Critique) avec justification.

### 7. Sauvegardes (`backup_recommender.py`)
- **Entrée**: Contraintes RPO/RTO, budget, volumétrie.
- **Traitement**: Algorithme de décision + validation LLM.
- **Sortie**: Stratégie complète + Script RMAN généré.

### 8. Restauration (`recovery_guide.py`)
- **Entrée**: Scénario de panne (Crash, Erreur humaine).
- **Traitement**: Génération de Playbook étape par étape.
- **Sortie**: Commandes RMAN/SQL validées syntaxiquement.

### 9. Interface (`dashboard.py`)
- **Techno**: Streamlit.
- **Fonctions**: Visualisation unifiée, Chatbot interactif, pilotage des modules.

## Stack Technique
- **Langage**: Python 3.9+
- **Frontend**: Streamlit
- **IA**: Groq API (Llama 3 70B) / OpenAI GPT-4
- **Vector Store**: ChromaDB
- **Data**: Pandas, JSON
- **Connexion DB**: cx_Oracle / oracledb

## Flux de Données Type
1. **Extraction**: `data_extractor` tire les logs depuis Oracle.
2. **Stockage**: Sauvegarde dans `data/audit_logs.csv`.
3. **Analyse**: `anomaly_detector` lit le CSV, appelle `llm_engine`.
4. **Enrichissement**: `llm_engine` récupère le contexte via `rag_setup`.
5. **Résultat**: JSON structuré affiché dans `dashboard.py`.
