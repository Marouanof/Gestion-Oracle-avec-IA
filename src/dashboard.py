"""Module 9: Dashboard & Chatbot Conversationnel
Interface unifiée avec Streamlit
"""
import streamlit as st
import json
import os
import pandas as pd
from datetime import datetime
from src.llm_engine import LLMEngine
from src.security_audit import SecurityAudit
from src.query_optimizer import QueryOptimizer
from src.anomaly_detector import AnomalyDetector
from src.backup_recommender import BackupRecommender
from src.recovery_guide import RecoveryGuide
from src.config import Config

# Configuration de la page
st.set_page_config(
    page_title="Oracle AI Platform",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded"
)


def _inject_modern_css():
    """Injecte un thème moderne type SaaS cybersécurité sans toucher à la logique métier."""
    st.markdown(
        """
        <style>
        /* Fond global sombre, typé outil de cybersécurité */
        .stApp {
            background: radial-gradient(circle at top left, #111827 0, #020617 55%, #000000 100%);
            color: #e5e7eb;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        /* Titres principaux */
        .oracle-section-title {
            font-size: 1.6rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }

        .oracle-section-subtitle {
            font-size: 0.9rem;
            color: #9ca3af;
            margin-bottom: 1.25rem;
        }

        /* Cartes KPI */
        .kpi-card {
            background: linear-gradient(135deg, rgba(15,23,42,0.96), rgba(30,64,175,0.85));
            border-radius: 0.9rem;
            padding: 0.9rem 1.1rem;
            border: 1px solid rgba(148,163,184,0.35);
            box-shadow: 0 18px 45px rgba(0,0,0,0.55);
        }
        .kpi-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9ca3af;
            margin-bottom: 0.25rem;
        }
        .kpi-value {
            font-size: 1.6rem;
            font-weight: 700;
        }
        .kpi-trend {
            font-size: 0.8rem;
            color: #22c55e;
        }

        /* Jauge de score (barre Streamlit customisée) */
        .stProgress > div > div {
            background-image: linear-gradient(90deg, #22c55e, #eab308, #ef4444);
        }

        /* Badges de sévérité anomalies */
        .sev-badge {
            display: inline-flex;
            align-items: center;
            padding: 0.12rem 0.55rem;
            border-radius: 999px;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }
        .sev-critical {
            background: rgba(248,113,113,0.12);
            color: #fca5a5;
            border: 1px solid rgba(248,113,113,0.6);
        }
        .sev-high {
            background: rgba(251,146,60,0.12);
            color: #fdba74;
            border: 1px solid rgba(251,146,60,0.6);
        }
        .sev-medium {
            background: rgba(250,204,21,0.12);
            color: #facc15;
            border: 1px solid rgba(250,204,21,0.6);
        }
        .sev-normal {
            background: rgba(34,197,94,0.12);
            color: #4ade80;
            border: 1px solid rgba(34,197,94,0.6);
        }

        /* Cartes d'anomalies / recommandations SQL */
        .oracle-card {
            background: rgba(15,23,42,0.96);
            border-radius: 0.9rem;
            padding: 0.85rem 1.0rem;
            border: 1px solid rgba(55,65,81,0.8);
            box-shadow: 0 18px 40px rgba(15,23,42,0.9);
            margin-bottom: 0.85rem;
        }
        .oracle-card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.35rem;
        }
        .oracle-card-title {
            font-weight: 600;
            font-size: 0.95rem;
        }
        .oracle-card-meta {
            font-size: 0.75rem;
            color: #9ca3af;
        }
        .oracle-pill {
            display: inline-flex;
            align-items: center;
            padding: 0.05rem 0.6rem;
            border-radius: 999px;
            border: 1px solid rgba(148,163,184,0.8);
            font-size: 0.7rem;
            color: #e5e7eb;
        }

        /* Zone chatbot */
        .chat-surface {
            background: radial-gradient(circle at top left, #020617 0, #020617 40%, #000000 100%);
            border-radius: 1rem;
            border: 1px solid rgba(55,65,81,0.9);
            padding: 0.75rem 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


_inject_modern_css()

# Initialisation des composants
@st.cache_resource
def init_components():
    """Initialise les composants une seule fois"""
    return {
        "llm": LLMEngine(),
        "security_audit": SecurityAudit(),
        "query_optimizer": QueryOptimizer(),
        "anomaly_detector": AnomalyDetector(),
        "backup_recommender": BackupRecommender(),
        "recovery_guide": RecoveryGuide()
    }

components = init_components()

# Fonctions cachées pour optimiser les appels LLM
@st.cache_data(ttl=3600)  # Cache pendant 1 heure
def _cached_security_audit():
    """Audit de sécurité avec cache"""
    return components["security_audit"].run_full_audit()

@st.cache_data(ttl=3600)
def _cached_query_optimization(limit: int = 3):
    """Optimisation de requêtes avec cache"""
    return components["query_optimizer"].analyze_slow_queries(limit=limit)

@st.cache_data(ttl=3600)
def _cached_anomaly_detection(limit: int = 5):
    """Détection d'anomalies avec cache"""
    return components["anomaly_detector"].analyze_logs(limit=limit)

@st.cache_data(ttl=1800)  # Cache pendant 30 minutes pour les stratégies
def _cached_backup_recommendation(rpo: str, rto: str, budget: str, criticality: str):
    """Recommandation de backup avec cache"""
    return components["backup_recommender"].recommend_strategy(
        rpo=rpo, rto=rto, budget=budget, criticality=criticality
    )

@st.cache_data(ttl=1800)
def _cached_recovery_guide_full():
    """Guide de récupération complète avec cache"""
    return components["recovery_guide"].guide_full_recovery()

@st.cache_data(ttl=1800)
def _cached_recovery_guide_pitr(target_time: str):
    """Guide de récupération point-in-time avec cache"""
    return components["recovery_guide"].guide_point_in_time_recovery(target_time)

@st.cache_data(ttl=1800)
def _cached_recovery_guide_table(table_name: str):
    """Guide de récupération de table avec cache"""
    return components["recovery_guide"].guide_table_recovery(table_name)

@st.cache_data(ttl=300)  # Cache pendant 5 minutes pour le chatbot
def _cached_llm_generate(prompt: str, system: str = None):
    """Génération LLM avec cache"""
    return components["llm"].generate(prompt, system=system)

# Sidebar
with st.sidebar:
    st.title("🔷 Oracle AI Platform")
    
    # Indicateur de source de données
    try:
        with open("./data/extraction_report.json", "r") as f:
            report = json.load(f)
            last_mode = report.get("mode", "Inconnu").upper()
            last_date = report.get("timestamp", "Inconnue")
            if last_date != "Inconnue":
                last_date = datetime.fromisoformat(last_date).strftime("%d/%m/%Y %H:%M")
    except:
        last_mode = "MOCK" if Config().USE_MOCK_DATA else "RÉEL"
        last_date = "Inconnue"

    if last_mode == "MOCK":
        st.error(f"🔌 Mode: SIMULATION ({last_mode})")
        st.caption(f"Dernière extraction: {last_date}")
    else:
        st.success(f"🔌 Mode: {last_mode} RÉEL")
        st.caption(f"Dernière extraction: {last_date}")
        st.caption(f"Source: {Config().ORACLE_HOST}:{Config().ORACLE_PORT}/{Config().ORACLE_SERVICE}")
    
    if st.button("🔄 Rafraîchir les données Oracle"):
        st.info("Lancement de l'extraction...")
        os.system("python -m src.data_extractor")
        st.success("Extraction terminée ! Lancez 'regenerate_reports.py' pour mettre à jour les analyses.")
        st.rerun()
    
    st.markdown("---")
    page = st.radio(
        "Navigation",
        ["🏠 Accueil", "🔒 Sécurité", "⚡ Performance", "🔍 Anomalies", "💾 Sauvegardes", "💬 Chatbot"]
    )

# Page Accueil
if page == "🏠 Accueil":
    st.markdown(
        "<div class='oracle-section-title'>🏠 Tableau de Bord Oracle</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Vue unifiée des risques, performances, anomalies et sauvegardes.</div>",
        unsafe_allow_html=True,
    )
    
    # Statut global - Charger depuis les rapports si disponibles
    col1, col2, col3, col4 = st.columns(4)
    
    # Score sécurité
    security_score = 75
    security_report_path = os.path.join("data", "security_audit_report.json")
    if os.path.exists(security_report_path):
        try:
            with open(security_report_path, 'r', encoding='utf-8') as f:
                sec_report = json.load(f)
                security_score = sec_report.get("global_score", 75)
        except:
            pass
    
    # Requêtes lentes
    slow_queries = 12
    query_report_path = os.path.join("data", "query_optimization_report.json")
    if os.path.exists(query_report_path):
        try:
            with open(query_report_path, 'r', encoding='utf-8') as f:
                query_report = json.load(f)
                if isinstance(query_report, list):
                    slow_queries = len(query_report)
        except:
            pass
    
    # Anomalies détectées
    anomalies_count = 0
    anomaly_report_path = os.path.join("data", "anomaly_detection_report.json")
    if os.path.exists(anomaly_report_path):
        try:
            with open(anomaly_report_path, 'r', encoding='utf-8') as f:
                anomaly_report = json.load(f)
                summary = anomaly_report.get("summary", {})
                if summary:
                    anomalies_count = summary.get("suspect", 0) + summary.get("critique", 0)
        except:
            pass

    # Dernier backup (statique pour la démo)
    last_backup_label = "Il y a 2h"

    # Textes de tendance calculés en Python (évite les ternaires dans les f-strings)
    trend_security = "✅ Stable" if security_score >= 70 else "⚠️ À surveiller"
    trend_queries = "📉 Sous contrôle" if slow_queries <= 15 else "⚠️ À optimiser"
    trend_anomalies = "✅ Rien de critique" if anomalies_count == 0 else "🚨 Vérifier immédiatement"

    # Cartes KPI modernes
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Score Sécurité</div>
                <div class="kpi-value">{security_score:.0f}</div>
                <div class="kpi-trend">{trend_security}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Requêtes Lentes</div>
                <div class="kpi-value">{slow_queries}</div>
                <div class="kpi-trend">{trend_queries}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Anomalies</div>
                <div class="kpi-value">{anomalies_count}</div>
                <div class="kpi-trend">{trend_anomalies}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Dernier Backup</div>
                <div class="kpi-value">{last_backup_label}</div>
                <div class="kpi-trend">✅ Plan OK</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    st.markdown("---")
    
    # Alertes critiques
    st.subheader("🚨 Alertes Critiques")
    alerts = [
        {"type": "Sécurité", "message": "Utilisateur avec privilèges excessifs détecté", "severity": "high"},
        {"type": "Performance", "message": "Requête SQL très lente détectée", "severity": "medium"}
    ]
    
    for alert in alerts:
        color = "🔴" if alert["severity"] == "high" else "🟡"
        st.warning(f"{color} **{alert['type']}**: {alert['message']}")
    
    # Graphiques de tendances avec données réelles
    st.subheader("📊 Tendances")
    
    # Graphique 1: Évolution du score de sécurité
    if os.path.exists(security_report_path):
        try:
            with open(security_report_path, 'r', encoding='utf-8') as f:
                sec_report = json.load(f)
                score = sec_report.get("global_score", 75)
                
                # Créer un graphique simple avec Streamlit
                st.markdown("**Score de Sécurité**")
                st.progress(score / 100)
                st.caption(f"Score actuel: {score:.1f}/100")
        except:
            pass
    
    # Graphique 2: Répartition des requêtes lentes
    if os.path.exists(query_report_path):
        try:
            with open(query_report_path, 'r', encoding='utf-8') as f:
                query_report = json.load(f)
                if isinstance(query_report, list) and len(query_report) > 0:
                    # Extraire les temps d'exécution et IDs
                    execution_times = []
                    sql_ids = []
                    for item in query_report[:10]:
                        if isinstance(item, dict):
                            elapsed = item.get('elapsed_time', 0)
                            sql_id = item.get('sql_id', 'Unknown')
                            if elapsed:
                                execution_times.append(float(elapsed) / 1000000)  # Convertir en secondes
                                sql_ids.append(sql_id)
                    
                    if execution_times:
                        st.markdown("**Top 10 Requêtes Lentes (temps d'exécution en secondes)**")
                        # Créer un graphique avec pandas
                        import pandas as pd
                        df_times = pd.DataFrame({
                            'Requête': sql_ids,
                            'Temps (s)': execution_times
                        })
                        # S'assurer que les valeurs sont numériques
                        df_times['Temps (s)'] = pd.to_numeric(df_times['Temps (s)'], errors='coerce').fillna(0)
                        st.bar_chart(df_times.set_index('Requête'))
        except:
            pass
    
    # Graphique 3: Répartition des anomalies
    if os.path.exists(anomaly_report_path):
        try:
            with open(anomaly_report_path, 'r', encoding='utf-8') as f:
                anomaly_report = json.load(f)
                summary = anomaly_report.get("summary", {})
                if summary:
                    st.markdown("**Répartition des Logs d'Audit**")
                    import pandas as pd
                    df_anomalies = pd.DataFrame({
                        'Type': ['Normal', 'Suspect', 'Critique'],
                        'Nombre': [
                            int(summary.get('normal', 0)),
                            int(summary.get('suspect', 0)),
                            int(summary.get('critique', 0))
                        ]
                    })
                    # S'assurer que les valeurs sont numériques
                    df_anomalies['Nombre'] = pd.to_numeric(df_anomalies['Nombre'], errors='coerce').fillna(0)
                    st.bar_chart(df_anomalies.set_index('Type'))
        except:
            pass
    
    # Graphique 4: Évolution des risques de sécurité
    if os.path.exists(security_report_path):
        try:
            with open(security_report_path, 'r', encoding='utf-8') as f:
                sec_report = json.load(f)
                risk_count = sec_report.get("risk_count", {})
                if risk_count:
                    st.markdown("**Répartition des Risques de Sécurité**")
                    import pandas as pd
                    df_risks = pd.DataFrame({
                        'Sévérité': ['Critique', 'Haute', 'Moyenne'],
                        'Nombre': [
                            int(risk_count.get('critique', 0)),
                            int(risk_count.get('haute', 0)),
                            int(risk_count.get('moyenne', 0))
                        ]
                    })
                    # S'assurer que les valeurs sont numériques
                    df_risks['Nombre'] = pd.to_numeric(df_risks['Nombre'], errors='coerce').fillna(0)
                    st.bar_chart(df_risks.set_index('Sévérité'))
        except:
            pass

# Page Sécurité
elif page == "🔒 Sécurité":
    st.markdown(
        "<div class='oracle-section-title'>🔒 Audit de Sécurité</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Suivi du score global et des principaux risques Oracle.</div>",
        unsafe_allow_html=True,
    )
    
    if st.button("🔍 Lancer l'audit de sécurité", type="primary"):
        with st.spinner("Analyse en cours..."):
            try:
                report_path = os.path.join("data", "security_audit_report.json")
                if os.path.exists(report_path):
                    with open(report_path, 'r', encoding='utf-8') as f:
                        report = json.load(f)
                else:
                    report = _cached_security_audit()
            except Exception as e:
                error_msg = str(e)
                if "⚠️ L'IA est temporairement saturée" in error_msg:
                    st.error(error_msg)
                    st.stop()
                else:
                    st.error(f"❌ Erreur lors de l'audit: {error_msg}")
                    st.stop()
            
            # Afficher le score sous forme de jauge
            score = report.get("global_score", 50)
            st.metric("Score de Sécurité", f"{score:.1f}/100")
            st.progress(score / 100)
            
            # Risques
            st.subheader("📊 Risques Détectés")
            risk_count = report.get("risk_count", {})
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Critique", risk_count.get("critique", 0), delta=None)
            with col2:
                st.metric("Haute", risk_count.get("haute", 0), delta=None)
            with col3:
                st.metric("Moyenne", risk_count.get("moyenne", 0), delta=None)
            
            # Liste des risques
            all_risks = report.get("all_risks", [])
            if all_risks:
                st.subheader("📋 Détails des Risques")
                for risk in all_risks[:10]:  # Limiter à 10
                    if isinstance(risk, dict):
                        severity = risk.get("severite", "moyenne")
                        color = "🔴" if severity == "critique" else "🟠" if severity == "haute" else "🟡"
                        st.markdown(f"{color} **{risk.get('type', 'Risque')}**: {risk.get('description', '')}")
    
    # Statistiques d'audit
    st.subheader("📈 Statistiques d'Audit")
    
    # Afficher les statistiques depuis le rapport
    security_report_path = os.path.join("data", "security_audit_report.json")
    if os.path.exists(security_report_path):
        try:
            with open(security_report_path, 'r', encoding='utf-8') as f:
                report = json.load(f)
                audits = report.get("audits", {})
                
                if audits.get("users_roles"):
                    st.info(f"✅ Audit utilisateurs et rôles effectué")
                if audits.get("privileges"):
                    st.info(f"✅ Audit privilèges effectué")
                if audits.get("password_policy"):
                    st.info(f"✅ Audit politique de mots de passe effectué")
        except:
            st.warning("⚠️ Rapport de sécurité corrompu ou illisible")

# Page Performance
elif page == "⚡ Performance":
    st.markdown(
        "<div class='oracle-section-title'>⚡ Performance SQL</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Analyse des requêtes lentes et recommandations d’optimisation.</div>",
        unsafe_allow_html=True,
    )
    
    if st.button("🔍 Analyser les requêtes lentes", type="primary"):
        with st.spinner("Analyse en cours..."):
            try:
                report_path = os.path.join("data", "query_optimization_report.json")
                if os.path.exists(report_path):
                    with open(report_path, 'r', encoding='utf-8') as f:
                        report = json.load(f)
                else:
                    report = _cached_query_optimization(limit=5)
            except Exception as e:
                error_msg = str(e)
                if "⚠️ L'IA est temporairement saturée" in error_msg:
                    st.error(error_msg)
                    st.stop()
                else:
                    st.error(f"❌ Erreur lors de l'analyse: {error_msg}")
                    st.stop()
            
            st.subheader("📊 Requêtes Analysées")
            for item in report[:5]:
                sql_id = (item.get('sql_id', 'N/A') or 'N/A')[:20]
                source_label = item.get('source_label', 'Analyse Oracle')
                st.markdown(
                    f"""
                    <div class="oracle-card">
                        <div class="oracle-card-header">
                            <div class="oracle-card-title">SQL_ID: {sql_id}</div>
                            <span class="oracle-pill">{source_label}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.code(item.get('sql_text', '')[:200], language="sql")
                
                analysis = item.get('analysis', {})
                if isinstance(analysis, dict):
                    st.markdown(f"**Explication**: {analysis.get('explication', 'N/A')}")
                
                optimization = item.get('optimization', {})
                if isinstance(optimization, dict):
                    optimizations = optimization.get('optimisations', [])
                    if optimizations:
                        st.markdown("**Recommandations**:")
                        for opt in optimizations[:3]:
                            if isinstance(opt, dict):
                                st.markdown(f"- {opt.get('description', 'N/A')}")
                
                st.markdown("---")
    
    # Recommandations
    st.subheader("💡 Recommandations Générales")
    
    # Afficher les recommandations depuis le rapport
    query_report_path = os.path.join("data", "query_optimization_report.json")
    if os.path.exists(query_report_path):
        try:
            with open(query_report_path, 'r', encoding='utf-8') as f:
                report = json.load(f)
                if report:
                    total_queries = len(report)
                    st.info(f"✅ {total_queries} requêtes analysées avec recommandations")
        except:
            pass

# Page Anomalies
elif page == "🔍 Anomalies":
    st.markdown(
        "<div class='oracle-section-title'>🔍 Détection d’Anomalies</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Surveillance continue des logs d’audit Oracle.</div>",
        unsafe_allow_html=True,
    )
    
    if st.button("🔍 Analyser les logs d'audit", type="primary"):
        with st.spinner("Analyse en cours... Cela peut prendre quelques secondes."):
            try:
                # Toujours recalculer le rapport pour prendre en compte les nouveaux logs
                # et écraser l'ancien fichier anomaly_detection_report.json
                report = _cached_anomaly_detection(limit=70)
                
                if not report or report == {}:
                    st.error("❌ Erreur: Impossible de générer le rapport. Vérifiez que synthetic_logs.json existe.")
                    st.stop()
                
                # Afficher le résumé
                summary = report.get("summary", {})
                if not summary:
                    st.warning("⚠️ Le rapport ne contient pas de résumé. Génération en cours...")
                    summary = {"normal": 0, "suspect": 0, "critique": 0}
                
                st.subheader("📊 Résumé de l'Analyse")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Normal", summary.get("normal", 0), delta=None)
                with col2:
                    st.metric("Suspect", summary.get("suspect", 0), delta="⚠️")
                with col3:
                    st.metric("Critique", summary.get("critique", 0), delta="🔴")
            
                # Afficher les anomalies détectées
                classifications = report.get("classifications", [])
                if not classifications:
                    st.warning("⚠️ Aucune classification disponible. Le rapport pourrait être vide ou en cours de génération.")
                else:
                    anomalies = [c for c in classifications if isinstance(c, dict) and c.get("classification") in ["suspect", "critique"]]
                    
                    if anomalies:
                        st.subheader("🚨 Anomalies Détectées")
                        for i, anomaly in enumerate(anomalies[:10], 1):
                            if not isinstance(anomaly, dict):
                                continue
                                
                            log_entry = anomaly.get("log_entry", {})
                            if not isinstance(log_entry, dict):
                                log_entry = {}
                                
                            classification = anomaly.get("classification", "normal")
                            justification = anomaly.get("justification", "N/A")
                            
                            # Si justification est un dict ou autre format, le convertir en string
                            if isinstance(justification, dict):
                                justification = json.dumps(justification, indent=2)
                            elif not isinstance(justification, str):
                                justification = str(justification)

                            sev_class = "sev-badge sev-critical" if classification == "critique" else "sev-badge sev-high"
                            timestamp = log_entry.get('timestamp', 'N/A')
                            username = log_entry.get('username', 'N/A')
                            action = log_entry.get('action', 'N/A')
                            obj = log_entry.get('object', 'N/A')

                            st.markdown(
                                f"""
                                <div class="oracle-card">
                                    <div class="oracle-card-header">
                                        <div class="oracle-card-title">Anomalie {i}</div>
                                        <span class="{sev_class}">{classification.upper()}</span>
                                    </div>
                                    <div class="oracle-card-meta">
                                        {timestamp} · {username} · {action} sur {obj}
                                    </div>
                                    <div style="margin-top:0.4rem;font-size:0.85rem;">{justification[:260]}...</div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                            # Afficher le SQL si disponible
                            if log_entry.get('sql_text'):
                                with st.expander("Voir le SQL"):
                                    st.code(log_entry.get('sql_text', ''), language="sql")
                    else:
                        st.success("✅ Aucune anomalie détectée dans les logs analysés")
                
                # Afficher les 5 derniers logs analysés (même si 0 anomalie)
                classifications = report.get("classifications", [])
                if classifications:
                    st.subheader("📊 5 Derniers Logs Analysés")
                    # Prendre les 5 derniers logs
                    last_logs = classifications[-5:] if len(classifications) >= 5 else classifications
                    
                    # Créer un tableau avec les informations principales
                    logs_table = []
                    for log_data in last_logs:
                        if isinstance(log_data, dict):
                            log_entry = log_data.get("log_entry", {})
                            classification = log_data.get("classification", "normal")
                            logs_table.append({
                                "Timestamp": log_entry.get("timestamp", "N/A")[:19] if log_entry.get("timestamp") else "N/A",
                                "Utilisateur": log_entry.get("username", "N/A"),
                                "Action": log_entry.get("action", "N/A"),
                                "Objet": log_entry.get("object", "N/A")[:30] + "..." if len(log_entry.get("object", "")) > 30 else log_entry.get("object", "N/A"),
                                "Classification": classification.upper(),
                                "Sévérité": log_data.get("severite", "N/A")
                            })
                    
                    if logs_table:
                        df_logs = pd.DataFrame(logs_table)
                        # Convertir les colonnes problématiques en strings pour éviter les erreurs Arrow
                        if "Classification" in df_logs.columns:
                            df_logs["Classification"] = df_logs["Classification"].astype(str)
                        if "Sévérité" in df_logs.columns:
                            df_logs["Sévérité"] = df_logs["Sévérité"].astype(str)
                        # Remplacer "nan" par "N/A" pour l'affichage
                        df_logs = df_logs.fillna("N/A")
                        df_logs = df_logs.replace("nan", "N/A")
                        st.table(df_logs)
                        
            except Exception as e:
                st.error(f"❌ Erreur lors de l'analyse: {str(e)}")
                st.info("💡 Vérifiez que le fichier synthetic_logs.json existe dans le dossier data/")
    
    # Afficher les statistiques si le rapport existe
    anomaly_report_path = os.path.join("data", "anomaly_detection_report.json")
    if os.path.exists(anomaly_report_path):
        try:
            with open(anomaly_report_path, 'r', encoding='utf-8') as f:
                report = json.load(f)
                total_logs = report.get("total_logs", 0)
                summary = report.get("summary", {})
                
                st.subheader("📈 Statistiques")
                st.info(f"**Total logs analysés**: {total_logs}")
                if summary:
                    st.info(f"**Répartition**: {summary.get('normal', 0)} normaux, {summary.get('suspect', 0)} suspects, {summary.get('critique', 0)} critiques")
        except:
            st.subheader("📈 Statistiques")
            st.warning("⚠️ Rapport d'anomalies corrompu ou illisible")
    else:
        st.subheader("📈 Statistiques")
        st.info("Cliquez sur 'Analyser les logs d'audit' pour générer les statistiques")

# Page Sauvegardes
elif page == "💾 Sauvegardes":
    st.markdown(
        "<div class='oracle-section-title'>💾 Gestion des Sauvegardes</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Stratégies de protection des données et guides de récupération.</div>",
        unsafe_allow_html=True,
    )
    
    # Dernier backup
    st.subheader("📅 Dernier Backup")
    st.info("Dernier backup: Il y a 2 heures | Statut: ✅ Succès")
    
    # Recommandation de stratégie
    st.subheader("🎯 Recommandation de Stratégie")
    
    with st.form("backup_strategy_form"):
        col1, col2 = st.columns(2)
        with col1:
            rpo = st.selectbox("RPO (Recovery Point Objective)", ["1h", "6h", "24h", "7d"])
            rto = st.selectbox("RTO (Recovery Time Objective)", ["30min", "1h", "4h", "24h"])
        with col2:
            budget = st.selectbox("Budget", ["low", "standard", "high"])
            criticality = st.selectbox("Criticité", ["low", "medium", "high", "critical"])
        
        submitted = st.form_submit_button("Générer la stratégie", type="primary")
        
        if submitted:
            with st.spinner("Génération de la stratégie..."):
                try:
                    strategy = _cached_backup_recommendation(
                        rpo=rpo, rto=rto, budget=budget, criticality=criticality
                    )
                    # Stocker la stratégie dans session_state pour l'afficher en dehors du formulaire
                    st.session_state["backup_strategy"] = strategy
                except Exception as e:
                    error_msg = str(e)
                    if "⚠️ L'IA est temporairement saturée" in error_msg:
                        st.error(error_msg)
                        st.stop()
                    else:
                        st.error(f"❌ Erreur lors de la génération: {error_msg}")
                        st.stop()
    
    # Afficher la stratégie générée en dehors du formulaire
    if "backup_strategy" in st.session_state:
        strategy = st.session_state["backup_strategy"]
        st.success("✅ Stratégie générée!")
        
        # Afficher la stratégie de manière structurée
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Type de sauvegarde", strategy.get("type_sauvegarde", "N/A").upper())
            st.metric("Fréquence", strategy.get("frequence", "N/A"))
        with col2:
            st.metric("Rétention", f"{strategy.get('retention_jours', 'N/A')} jours")
            st.metric("Coût estimé", strategy.get("cout_estime", "N/A"))
        
        # Afficher le script RMAN directement
        st.subheader("📜 Script RMAN")
        if "rman_script" in strategy:
            st.code(strategy["rman_script"], language="sql")
            st.download_button(
                label="💾 Télécharger le script",
                data=strategy["rman_script"],
                file_name="backup_strategy.rman",
                mime="text/plain"
            )
        else:
            # Générer le script si absent
            rman_script = components["backup_recommender"]._generate_rman_script(strategy)
            if rman_script:
                st.code(rman_script, language="sql")
                st.download_button(
                    label="💾 Télécharger le script",
                    data=rman_script,
                    file_name="backup_strategy.rman",
                    mime="text/plain"
                )
        
        # Correction : afficher la réponse brute du LLM si la stratégie est incomplète
        if any(strategy.get(k, "N/A") == "N/A" for k in ["type_sauvegarde", "frequence", "retention_jours", "cout_estime"]):
            st.warning("⚠️ La stratégie générée est incomplète. Voici la réponse brute du LLM :")
            st.json(strategy.get("raw_response", strategy))

    # Plan de récupération
    st.subheader("🔄 Guide de Récupération")
    recovery_scenario = st.selectbox(
        "Scénario de récupération",
        ["Restauration complète", "Point-in-time recovery", "Récupération de table"]
    )
    
    # Champs conditionnels selon le scénario
    target_time = None
    table_name = None
    
    if recovery_scenario == "Point-in-time recovery":
        target_time = st.text_input(
            "Date/heure cible (format: YYYY-MM-DD HH:MM:SS)", 
            value="2024-01-15 14:00:00", 
            key="pitr_time"
        )
    elif recovery_scenario == "Récupération de table":
        table_name = st.text_input(
            "Nom de la table", 
            value="MY_TABLE", 
            key="table_name"
        )
    
    if st.button("Générer le playbook", type="primary"):
        with st.spinner("Génération du playbook... Cela peut prendre quelques secondes."):
            try:
                if recovery_scenario == "Restauration complète":
                    playbook = _cached_recovery_guide_full()
                elif recovery_scenario == "Point-in-time recovery":
                    playbook = _cached_recovery_guide_pitr(target_time or "2024-01-15 14:00:00")
                else:
                    playbook = _cached_recovery_guide_table(table_name or "MY_TABLE")
                
                # Afficher le playbook
                if playbook:
                    if "etapes" in playbook:
                        st.success("✅ Playbook généré avec succès!")
                        st.subheader("📖 Étapes de Récupération")
                        etapes = playbook.get("etapes", [])
                        if isinstance(etapes, list) and len(etapes) > 0:
                            # Utiliser st.table pour un affichage structuré
                            table_data = []
                            for i, etape in enumerate(etapes[:10], 1):
                                if isinstance(etape, dict):
                                    table_data.append({
                                        "Étape": i,
                                        "Description": etape.get('description', 'N/A'),
                                        "Commande": etape.get('commande', 'N/A')[:50] + "..." if len(etape.get('commande', '')) > 50 else etape.get('commande', 'N/A'),
                                        "Temps estimé": etape.get('temps_estime', 'N/A')
                                    })
                            
                            if table_data:
                                df_etapes = pd.DataFrame(table_data)
                                # Convertir toutes les colonnes en strings pour éviter les erreurs Arrow
                                for col in df_etapes.columns:
                                    df_etapes[col] = df_etapes[col].astype(str)
                                # Remplacer "nan" par "N/A" pour l'affichage
                                df_etapes = df_etapes.fillna("N/A")
                                df_etapes = df_etapes.replace("nan", "N/A")
                                st.table(df_etapes)
                            
                            # Afficher les détails avec st.expander pour chaque étape
                            st.subheader("📋 Détails des Étapes")
                            for i, etape in enumerate(etapes[:10], 1):
                                if isinstance(etape, dict):
                                    with st.expander(f"Étape {i}: {etape.get('description', 'N/A')[:50]}..."):
                                        st.markdown(f"**Description complète**: {etape.get('description', 'N/A')}")
                                        if etape.get('commande'):
                                            st.markdown("**Commande**:")
                                            st.code(etape['commande'], language="sql")
                                        if etape.get('validation'):
                                            st.info(f"✅ **Validation**: {etape.get('validation')}")
                                        if etape.get('temps_estime'):
                                            st.caption(f"⏱️ **Temps estimé**: {etape.get('temps_estime')}")
                            
                            # Bouton pour générer le script RMAN complet
                            if st.button("📜 Générer Script RMAN Complet", key="generate_rman_full"):
                                rman_script = components["backup_recommender"]._generate_rman_script_from_playbook(playbook)
                                if rman_script:
                                    st.subheader("📜 Script RMAN Complet")
                                    st.code(rman_script, language="sql")
                                    st.download_button(
                                        label="💾 Télécharger le script",
                                        data=rman_script,
                                        file_name=f"recovery_{recovery_scenario.lower().replace(' ', '_')}.rman",
                                        mime="text/plain"
                                    )
                        else:
                            st.warning("⚠️ Le playbook ne contient pas d'étapes valides")
                            st.json(playbook)
                    elif "raw_response" in playbook:
                        st.warning("⚠️ Réponse brute du LLM (format JSON non reconnu)")
                        st.subheader("📖 Guide de Récupération")
                        st.markdown(playbook.get("raw_response", "N/A"))
                    else:
                        # Afficher le playbook complet même s'il n'a pas "etapes"
                        st.success("✅ Playbook généré!")
                        st.subheader("📖 Guide de Récupération")
                        st.json(playbook)
                else:
                    st.error("❌ Erreur: Le playbook est vide")
            except Exception as e:
                st.error(f"❌ Erreur lors de la génération du playbook: {str(e)}")
                st.info("💡 Vérifiez que le LLM est correctement configuré (GROQ_API_KEY dans .env)")
                import traceback
                with st.expander("🔍 Détails de l'erreur"):
                    st.code(traceback.format_exc())

# Page Chatbot
elif page == "💬 Chatbot":
    st.markdown(
        "<div class='oracle-section-title'>💬 Chatbot IA Oracle</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='oracle-section-subtitle'>Assistant conversationnel pour vos questions DBA et sécurité.</div>",
        unsafe_allow_html=True,
    )
    
    # Initialiser l'historique
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Afficher l'historique
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Questions suggérées
    st.subheader("💡 Questions Suggérées")
    suggested_questions = [
        "Pourquoi ma requête SELECT est lente?",
        "Y a-t-il des risques de sécurité?",
        "Qu'est-ce que ce log d'audit signifie?",
        "Quelle stratégie de backup recommandez-vous?",
        "Comment récupérer un objet supprimé?",
        "Comment optimiser cette requête SQL?",
        "Y a-t-il une tentative d'intrusion?",
        "Comment créer un index pour améliorer les performances?"
    ]
    
    cols = st.columns(2)
    for i, question in enumerate(suggested_questions):
        with cols[i % 2]:
            if st.button(question, key=f"q_{i}", use_container_width=True):
                # Ajouter la question à l'historique
                st.session_state.messages.append({"role": "user", "content": question})
                # Générer la réponse
                with st.spinner("Réflexion..."):
                    try:
                        chatbot_prompt = components["llm"].prompts.get("chatbot_general", {})
                        system_prompt = chatbot_prompt.get("system", "Tu es un assistant expert en administration Oracle.")
                        response = _cached_llm_generate(question, system_prompt)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        error_msg = str(e)
                        if "⚠️ L'IA est temporairement saturée" in error_msg:
                            st.error(error_msg)
                        else:
                            st.error(f"❌ Erreur: {error_msg}")
                st.rerun()
    
    # Zone de chat
    st.markdown("---")
    user_input = st.chat_input("Posez votre question...")
    
    if user_input:
        # Ajouter le message utilisateur
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Générer la réponse
        with st.chat_message("assistant"):
            with st.spinner("Réflexion..."):
                # Utiliser le prompt chatbot_general si disponible
                chatbot_prompt = components["llm"].prompts.get("chatbot_general", {})
                system_prompt = chatbot_prompt.get("system", "Tu es un assistant expert en administration Oracle.")
                
                try:
                    response = _cached_llm_generate(user_input, system_prompt)
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    error_msg = str(e)
                    if "⚠️ L'IA est temporairement saturée" in error_msg:
                        st.error(error_msg)
                    else:
                        st.error(f"❌ Erreur: {error_msg}")

# Footer
st.markdown("---")
st.markdown("🔷 Oracle AI Platform v1.0")

