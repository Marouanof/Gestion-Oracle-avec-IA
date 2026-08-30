# Oracle AI Platform - Gestion Oracle avec IA

Plateforme d'administration intelligente de bases de données **Oracle** : audit de sécurité, optimisation des requêtes, détection d'anomalies, stratégies de sauvegarde RPO/RTO et assistant conversationnel, le tout propulsé par un **LLM (Groq/OpenAI/Ollama)** et une base de connaissances **RAG (ChromaDB)**.

> Projet développé dans le cadre du cycle d'ingénieur LSI à la FST de Tanger.

## Fonctionnalités

| Module | Description |
| :--- | :--- |
| 🔒 **Audit de sécurité** | Analyse des utilisateurs, rôles et privilèges Oracle ; score /100 et risques critiques générés par LLM. |
| ⚡ **Optimisation des requêtes** | Analyse des plans d'exécution (Full Table Scan, jointures coûteuses) et recommandations concrètes (index, hints). |
| 🕵️ **Détection d'anomalies** | Classification des logs d'audit (Normal / Suspect / Critique) via analyse LLM (injection SQL, accès hors heures...). |
| 💾 **Sauvegardes intelligentes** | Stratégie de backup selon les contraintes RPO/RTO/budget/criticité + script RMAN généré. |
| 🛟 **Restauration assistée** | Playbook de récupération étape par étape (Flashback, RMAN) pour les scénarios de panne. |
| 🤖 **Chatbot Oracle (RAG)** | Assistant conversationnel alimenté par une base de connaissances Oracle (indexée dans ChromaDB). |
| 📊 **Dashboard Streamlit** | Interface unifiée : vue d'ensemble, sécurité, performance, anomalies, sauvegardes, chatbot. |

## Aperçu

![Vue d'ensemble](screenshots/overview.png)
![Sécurité](screenshots/securite.png)
![Performance](screenshots/performance.png)
![Anomalies](screenshots/anomalies.png)
![Sauvegardes](screenshots/sauvegardes.png)
![Chatbot IA](screenshots/chatbot.png)

## Stack technique

- **Langage** : Python 3.11+ (testé sur 3.13)
- **Interface** : Streamlit
- **IA** : Groq (modèle `qwen/qwen3.8-27b`, `llama-3.3-70b-versatile`, etc.), fallback OpenAI / Ollama / Anthropic
- **RAG** : ChromaDB + `all-MiniLM-L6-v2` (embeddings locaux)
- **Données** : Pandas / JSON / CSV
- **Base** : Oracle 23c / 19c via `oracledb` (connexion SYSDBA automatique)

## Démarrage rapide

### 1. Sans base Oracle (mode démo, ~30 secondes)

```bash
python -m venv venv
venv\Scripts\activate          # Windows  |  source venv/bin/activate  (Linux/macOS)
pip install -r requirements.txt
copy .env.example .env         # Windows  |  cp .env.example .env  (Linux/macOS)

python run.py dashboard        # ou : python -m streamlit run src/dashboard.py
```

Le dashboard démarre en **Mode Réel** si Oracle est joignable, sinon en **Mode Mock** (données synthétiques) — idéal pour une démo sans infrastructure.

### 2. Avec une vraie base Oracle (Docker)

```bash
docker run -d --name oracle-free -p 1521:1521 \
  -e ORACLE_PASSWORD=oracle -e ORACLE_DATABASE=ORCL \
  gvenzl/oracle-free:23-slim
```

Puis éditer `.env` :

```env
USE_MOCK_DATA=False
ORACLE_HOST=localhost
ORACLE_PORT=1521
ORACLE_SERVICE=ORCL
ORACLE_USER=sys
ORACLE_PASSWORD=oracle
```

Extraire les données réelles puis lancer le dashboard :

```bash
python run.py extract
python run.py dashboard
```

> Le mode SYSDBA est activé automatiquement quand `ORACLE_USER=sys`.

### 3. IA : clé API optionnelle

Sans clé, le système fonctionne en **simulation IA** (réponses structurées locales). Pour des réponses réelles, créer une clé sur [console.groq.com](https://console.groq.com) et :

```env
LLM_PROVIDER=groq
GROQ_API_KEY=votre_cle_groq
GROQ_MODEL=qwen/qwen3.8-27b
```

## Commandes CLI

| Commande | Action |
| :--- | :--- |
| `python run.py dashboard` | Lancer le dashboard Streamlit |
| `python run.py extract` | Extraire les données depuis Oracle (`audit_logs`, utilisateurs/rôles, événements) |
| `python run.py setup` | Initialiser la base vectorielle RAG |
| `python run.py audit` | Lancer l'audit de sécurité |
| `python run.py optimize` | Analyser les plans d'exécution |
| `python run.py anomalies` | Détecter les anomalies d'audit |
| `python run.py backup` | Recommander une stratégie de sauvegarde |
| `python run.py test` | Lancer la suite de tests |

## Tests

```bash
python -m pytest            # Tests rapides (hors-ligne, mode mock) - 13 tests
python -m pytest -m slow    # Tests lourds (téléchargement modèle RAG, appels API réels)
```

## Architecture

```mermaid
graph TD
    User[Utilisateur] --> Frontend[Dashboard Streamlit]
    Frontend --> Global[Vue d'ensemble]
    Frontend --> Sec[Audit de sécurité]
    Frontend --> Perf[Optimisation requêtes]
    Frontend --> Anom[Détection anomalies]
    Frontend --> Backup[Sauvegardes RPO/RTO]
    Frontend --> Chat[Chatbot RAG]

    subgraph "IA"
        LLM[LLM Engine] --> RAG[RAG Setup]
        RAG --> Chroma[(ChromaDB)]
        LLM --> Prompts[prompts.yaml]
    end

    Sec --> LLM
    Perf --> LLM
    Anom --> LLM
    Backup --> LLM
    Chat --> LLM

    subgraph "Données"
        Ext[data_extractor] --> Oracle[(Oracle DB)]
        Ext --> CSV[(data/*.csv, *.json)]
    end

    CSV --> Sec
    CSV --> Perf
    CSV --> Anom
```

## Structure du projet

```
├── run.py                  # Point d'entrée CLI
├── requirements.txt        # Dépendances
├── src/
│   ├── dashboard.py        # Interface Streamlit
│   ├── data_extractor.py   # Extraction Oracle (oracledb)
│   ├── security_audit.py   # Audit de sécurité
│   ├── query_optimizer.py  # Optimisation des requêtes
│   ├── anomaly_detector.py # Détection d'anomalies
│   ├── backup_recommender.py # Sauvegardes intelligentes
│   ├── recovery_guide.py   # Playbooks de restauration
│   ├── rag_setup.py        # Indexation ChromaDB + embeddings
│   ├── llm_engine.py       # Moteur LLM (multi-provider + cache)
│   └── config.py           # Configuration (.env)
├── data/                   # Données & rapports générés (non versionnés)
├── tests/                  # Tests unitaires
└── screenshots/            # Captures d'écran du dashboard
```

## Licence

MIT — voir [LICENSE](LICENSE).