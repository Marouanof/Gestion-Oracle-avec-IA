# Gestion_Oracle_DB

> **Projet académique réalisé à la Faculté des Sciences et Techniques de Tanger (FSTT), dans le cadre du cycle d'ingénieur LSI.**

Ce projet est une plateforme d'analyse, d'audit et d'optimisation de bases de données Oracle. Il combine des scripts Python, des rapports automatisés, et des outils d'intelligence artificielle pour améliorer la sécurité, la performance et la résilience des bases de données.

## Structure du projet

- **regenerate.py** : Script principal pour régénérer les rapports à partir des données.
- **run.py** : Point d'entrée pour exécuter le projet.
- **requirements.txt** : Liste des dépendances Python nécessaires.
- **data/** : Dossier contenant les fichiers de données, rapports, logs et configurations.
  - `anomaly_detection_report.json` : Rapport sur les anomalies détectées.
  - `audit_logs.csv` : Logs d'audit de la base de données.
  - `execution_plans.csv` : Plans d'exécution des requêtes SQL.
  - `extraction_report.json` : Rapport d'extraction de données.
  - `llm_cache.json` : Cache pour le moteur LLM.
  - `oracle_configs.csv` : Configurations Oracle.
  - `performance_metrics.csv` : Métriques de performance.
  - `prompts.yaml` : Prompts pour le moteur LLM.
  - `query_optimization_report.json` : Rapport d'optimisation des requêtes.
  - `security_audit_report.json` : Rapport d'audit de sécurité.
  - `security_config.json` : Configuration de sécurité.
  - `synthetic_logs.json` : Logs synthétiques pour tests.
  - `system_events.csv` : Événements système.
  - `chroma_db/` : Base de données Chroma pour le stockage vectoriel.
- **scripts/** : Scripts Python pour la génération de rapports et de logs.
  - `generate_audit_logs.py` : Génère les logs d'audit.
  - `regenerate_reports.py` et `regenerate_reports_simple.py` : Régénèrent les rapports à partir des données.
- **src/** : Code source principal du projet.
  - `anomaly_detector.py` : Détection d'anomalies.
  - `backup_recommender.py` : Recommandations de sauvegarde.
  - `config.py` : Gestion de la configuration.
  - `dashboard.py` : Tableau de bord d'analyse.
  - `data_extractor.py` : Extraction de données.
  - `llm_engine.py` : Moteur d'intelligence artificielle.
  - `query_optimizer.py` : Optimisation des requêtes SQL.
  - `rag_setup.py` : Configuration du RAG (Retrieval-Augmented Generation).
  - `recovery_guide.py` : Guide de récupération.
  - `security_audit.py` : Audit de sécurité.
- **tests/** : Tests unitaires pour les modules principaux.

## Fonctionnalités principales

- **Audit de sécurité** : Analyse la configuration et les logs pour détecter les failles.
- **Détection d'anomalies** : Utilise des algorithmes pour repérer des comportements inhabituels.
- **Optimisation des requêtes** : Génère des rapports pour améliorer la performance SQL.
- **Recommandations de sauvegarde et récupération** : Propose des stratégies pour la résilience des données.
- **Tableau de bord** : Visualisation des métriques et rapports.
- **Intégration LLM** : Utilisation de modèles de langage pour l'analyse avancée et la génération de rapports.

## Installation

1. Cloner le dépôt :
   ```bash
   git clone <url-du-repo>
   ```
2. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
3. Configurer les fichiers dans `data/` selon vos besoins.

## Utilisation

- Pour générer ou régénérer les rapports :
  ```bash
  python regenerate.py
  ```
- Pour lancer le projet principal :
  ```bash
  python run.py
  ```

## Bonnes pratiques

- Ne pas modifier les fichiers dans `data/` manuellement sauf pour la configuration.
- Les scripts dans `scripts/` sont à utiliser pour la génération ou la régénération des rapports et logs.
- Les tests sont dans le dossier `tests/` et peuvent être lancés avec `pytest`.

## Contribution

Les contributions sont les bienvenues ! Merci de suivre les conventions de code et d'ajouter des tests pour toute nouvelle fonctionnalité.

## Licence

Ce projet est sous licence MIT.
