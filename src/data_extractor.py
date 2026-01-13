"""Module 1: Extraction de Données Oracle (Mode Mock)
Lit les données depuis CSV/JSON pour simuler une base Oracle
"""
import pandas as pd
import json
import os
import oracledb
from datetime import datetime
from typing import Dict, List, Optional
from src.config import Config

class OracleDataExtractor:
    """Extracteur de données Oracle (mode mock ou réel)"""
    
    def __init__(self):
        self.config = Config()
        self.data_dir = os.path.join(".", "data")
        self.connection = None
        
    def connect(self) -> bool:
        """Établit la connexion à Oracle ou simule le succès en mode mock"""
        if self.config.USE_MOCK_DATA:
            print("✅ Mode mock activé: lecture depuis fichiers CSV/JSON")
            return True
        
        try:
            # Paramètres de connexion
            conn_params = {
                "user": self.config.ORACLE_USER,
                "password": self.config.ORACLE_PASSWORD,
                "host": self.config.ORACLE_HOST,
                "port": self.config.ORACLE_PORT,
                "service_name": self.config.ORACLE_SERVICE
            }
            
            # Gestion automatique du mode SYSDBA pour l'utilisateur sys
            if self.config.ORACLE_USER.lower() == "sys":
                conn_params["mode"] = oracledb.SYSDBA
            
            # Connexion en mode Thin (pas besoin de client Oracle installé)
            self.connection = oracledb.connect(**conn_params)
            print(f"✅ Connecté à Oracle Docker: {self.config.ORACLE_HOST}:{self.config.ORACLE_PORT}/{self.config.ORACLE_SERVICE}")
            return True
        except Exception as e:
            print(f"❌ Erreur de connexion Oracle: {e}")
            return False
    
    def disconnect(self):
        """Ferme la connexion"""
        if self.connection:
            self.connection.close()
            print("✅ Déconnecté d'Oracle")
        elif self.config.USE_MOCK_DATA:
            print("✅ Mode mock: pas de connexion à fermer")

    def _query_to_df(self, query: str, params: list = None) -> pd.DataFrame:
        """Exécute une requête et retourne un DataFrame sans warnings Pandas"""
        if not self.connection:
            return pd.DataFrame()
        
        cursor = self.connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Récupérer les noms de colonnes
            columns = [col[0] for col in cursor.description]
            # Récupérer les données
            data = cursor.fetchall()
            return pd.DataFrame(data, columns=columns)
        finally:
            cursor.close()

    def _load_csv(self, filename: str) -> pd.DataFrame:
        """Charge un fichier CSV"""
        filepath = os.path.join(self.data_dir, filename)
        if os.path.exists(filepath):
            return pd.read_csv(filepath)
        return pd.DataFrame()
    
    def _load_json(self, filename: str) -> Dict:
        """Charge un fichier JSON avec gestion d'erreurs"""
        filepath = os.path.join(self.data_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if not content:
                        return {}
                    return json.loads(content)
            except (json.JSONDecodeError, Exception) as e:
                print(f"⚠️ Erreur chargement JSON {filename}: {e}")
                return {}
        return {}
    
    def extract_audit_logs(self, limit: int = 1000) -> pd.DataFrame:
        """Extrait les logs d'audit depuis Oracle ou fichiers mock"""
        if not self.config.USE_MOCK_DATA and self.connection:
            try:
                # Tentative d'ouverture de la PDB si elle ne l'est pas
                if self.config.ORACLE_USER.lower() == "sys":
                    try:
                        cursor = self.connection.cursor()
                        cursor.execute(f"ALTER PLUGGABLE DATABASE {self.config.ORACLE_SERVICE} OPEN")
                        cursor.close()
                    except:
                        pass # Déjà ouverte ou erreur ignorée

                query = "SELECT * FROM UNIFIED_AUDIT_TRAIL ORDER BY EVENT_TIMESTAMP DESC FETCH FIRST :1 ROWS ONLY"
                return self._query_to_df(query, [limit])
            except Exception as e:
                if "ORA-14554" in str(e):
                    print("⏳ Oracle est encore en phase de démarrage (CBO indisponible).")
                print(f"⚠️ Erreur extraction audit (Oracle): {e}. Fallback sur mock.")
        
        # Mode mock ou fallback
        df = self._load_csv("audit_logs.csv")
        
        if not df.empty:
            # Convertir timestamp en datetime si nécessaire
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            return df.head(limit)
        
        # Fallback sur synthetic_logs.json
        logs_data = self._load_json("synthetic_logs.json")
        logs = logs_data.get("logs", [])
        
        if logs:
            df = pd.DataFrame(logs)
            # Convertir timestamp en datetime si nécessaire
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            return df.head(limit)
        return pd.DataFrame()
    
    def extract_execution_plans(self, limit: int = 100) -> pd.DataFrame:
        """Extrait les plans d'exécution depuis Oracle ou fichiers mock"""
        if not self.config.USE_MOCK_DATA and self.connection:
            try:
                # Récupérer les plans complets (OPERATION, COST, CARDINALITY...)
                # et filtrer fortement les schémas/SQL internes Oracle pour avoir
                # des requêtes "métier" plus pertinentes.
                query = """
                SELECT *
                FROM (
                    SELECT 
                        s.SQL_ID,
                        s.SQL_TEXT,
                        s.EXECUTIONS,
                        s.ELAPSED_TIME,
                        s.CPU_TIME,
                        s.BUFFER_GETS,
                        s.DISK_READS,
                        p.OPERATION,
                        p.OPTIONS,
                        p.OBJECT_NAME,
                        p.COST,
                        p.CARDINALITY,
                        ROW_NUMBER() OVER (
                            PARTITION BY s.SQL_ID 
                            ORDER BY p.ID
                        ) AS STEP_ORDER,
                        DENSE_RANK() OVER (
                            ORDER BY s.ELAPSED_TIME DESC
                        ) AS SQL_RANK
                    FROM V$SQL s
                    JOIN V$SQL_PLAN p 
                        ON s.SQL_ID = p.SQL_ID 
                       AND s.CHILD_NUMBER = p.CHILD_NUMBER
                    WHERE s.PARSING_SCHEMA_NAME NOT IN (
                              'SYS','SYSTEM','DBSNMP','ORDSYS','MDSYS',
                              'DVSYS','AUDSYS','XDB','GSMADMIN_INTERNAL',
                              'OUTLN','SYSBACKUP','SYSRAC'
                          )
                      AND s.SQL_TEXT NOT LIKE 'SELECT % FROM V$%'
                      AND s.SQL_TEXT NOT LIKE '%DBA_TAB_STATISTICS%'
                      AND s.SQL_TEXT NOT LIKE '%DBA_IND_STATISTICS%'
                      AND s.SQL_TEXT NOT LIKE '%DBMS_AQADM_SYS%'
                      AND s.SQL_TEXT NOT LIKE '%/* Oracle Internal SQL */%'
                      AND s.ELAPSED_TIME > 0
                )
                WHERE SQL_RANK <= :1
                ORDER BY SQL_RANK, STEP_ORDER
                """
                return self._query_to_df(query, [limit])
            except Exception as e:
                print(f"⚠️ Erreur extraction plans (Oracle): {e}. Fallback sur mock.")

        # Mode mock ou fallback
        df = self._load_csv("execution_plans.csv")
        
        if df.empty:
            # Générer des données mock
            mock_data = []
            sql_ids = [f"SQL_{i:06d}" for i in range(1, limit + 1)]
            for sql_id in sql_ids:
                mock_data.append({
                    "SQL_ID": sql_id,
                    "SQL_TEXT": f"SELECT * FROM TABLE_{sql_id[-3:]} WHERE id = :1",
                    "EXECUTIONS": 100 + (hash(sql_id) % 1000),
                    "ELAPSED_TIME": 5000000 + (hash(sql_id) % 10000000),
                    "CPU_TIME": 2000000 + (hash(sql_id) % 5000000),
                    "BUFFER_GETS": 1000 + (hash(sql_id) % 5000),
                    "DISK_READS": hash(sql_id) % 100,
                    "OPERATION": "TABLE ACCESS FULL" if hash(sql_id) % 2 == 0 else "INDEX RANGE SCAN",
                    "OPTIONS": "",
                    "OBJECT_NAME": f"TABLE_{sql_id[-3:]}",
                    "COST": 100 + (hash(sql_id) % 1000),
                    "CARDINALITY": 1000 + (hash(sql_id) % 10000)
                })
            df = pd.DataFrame(mock_data)
        
        return df.head(limit)
    
    def extract_security_config(self) -> Dict:
        """Extrait la configuration de sécurité depuis Oracle ou fichiers mock"""
        if not self.config.USE_MOCK_DATA and self.connection:
            try:
                config = {}
                config['users'] = self._query_to_df("SELECT USERNAME, ACCOUNT_STATUS, CREATED, PROFILE, DEFAULT_TABLESPACE, TEMPORARY_TABLESPACE FROM DBA_USERS FETCH FIRST 100 ROWS ONLY").to_dict(orient='records')
                config['roles'] = self._query_to_df("SELECT ROLE, PASSWORD_REQUIRED, AUTHENTICATION_TYPE FROM DBA_ROLES").to_dict(orient='records')
                config['system_privileges'] = self._query_to_df("SELECT GRANTEE, PRIVILEGE, ADMIN_OPTION FROM DBA_SYS_PRIVS FETCH FIRST 200 ROWS ONLY").to_dict(orient='records')
                config['object_privileges'] = self._query_to_df("SELECT GRANTEE, OWNER, TABLE_NAME, PRIVILEGE, GRANTABLE FROM DBA_TAB_PRIVS FETCH FIRST 200 ROWS ONLY").to_dict(orient='records')
                config['password_profiles'] = self._query_to_df("SELECT PROFILE, RESOURCE_NAME, LIMIT FROM DBA_PROFILES WHERE RESOURCE_TYPE = 'PASSWORD'").to_dict(orient='records')
                return config
            except Exception as e:
                print(f"⚠️ Erreur extraction sécurité (Oracle): {e}. Fallback sur mock.")

        # Mode mock ou fallback
        config = self._load_json("security_config.json")
        
        if not config:
            # Générer des données mock
            config = {
                "users": [
                    {
                        "USERNAME": "ADMIN",
                        "ACCOUNT_STATUS": "OPEN",
                        "CREATED": "2024-01-01",
                        "PROFILE": "DEFAULT",
                        "DEFAULT_TABLESPACE": "USERS",
                        "TEMPORARY_TABLESPACE": "TEMP"
                    },
                    {
                        "USERNAME": "USER1",
                        "ACCOUNT_STATUS": "OPEN",
                        "CREATED": "2024-01-02",
                        "PROFILE": "DEFAULT",
                        "DEFAULT_TABLESPACE": "USERS",
                        "TEMPORARY_TABLESPACE": "TEMP"
                    },
                    {
                        "USERNAME": "TEST_USER",
                        "ACCOUNT_STATUS": "EXPIRED",
                        "CREATED": "2024-01-05",
                        "PROFILE": "DEFAULT",
                        "DEFAULT_TABLESPACE": "USERS",
                        "TEMPORARY_TABLESPACE": "TEMP"
                    },
                    {
                        "USERNAME": "OLD_USER",
                        "ACCOUNT_STATUS": "LOCKED",
                        "CREATED": "2023-06-01",
                        "PROFILE": "DEFAULT",
                        "DEFAULT_TABLESPACE": "USERS",
                        "TEMPORARY_TABLESPACE": "TEMP"
                    }
                ],
                "roles": [
                    {"ROLE": "DBA", "PASSWORD_REQUIRED": "YES", "AUTHENTICATION_TYPE": "NONE"},
                    {"ROLE": "CONNECT", "PASSWORD_REQUIRED": "NO", "AUTHENTICATION_TYPE": "NONE"},
                    {"ROLE": "RESOURCE", "PASSWORD_REQUIRED": "NO", "AUTHENTICATION_TYPE": "NONE"}
                ],
                "system_privileges": [
                    {"GRANTEE": "ADMIN", "PRIVILEGE": "DBA", "ADMIN_OPTION": "YES"},
                    {"GRANTEE": "ADMIN", "PRIVILEGE": "CREATE ANY TABLE", "ADMIN_OPTION": "YES"},
                    {"GRANTEE": "USER1", "PRIVILEGE": "CREATE SESSION", "ADMIN_OPTION": "NO"},
                    {"GRANTEE": "TEST_USER", "PRIVILEGE": "CREATE ANY TABLE", "ADMIN_OPTION": "NO"}
                ],
                "object_privileges": [
                    {"GRANTEE": "USER1", "OWNER": "ADMIN", "TABLE_NAME": "EMPLOYEES", "PRIVILEGE": "SELECT", "GRANTABLE": "NO"},
                    {"GRANTEE": "USER1", "OWNER": "ADMIN", "TABLE_NAME": "ORDERS", "PRIVILEGE": "SELECT", "GRANTABLE": "NO"}
                ],
                "password_profiles": [
                    {"PROFILE": "DEFAULT", "RESOURCE_NAME": "PASSWORD_LIFE_TIME", "LIMIT": "180"},
                    {"PROFILE": "DEFAULT", "RESOURCE_NAME": "PASSWORD_REUSE_MAX", "LIMIT": "UNLIMITED"},
                    {"PROFILE": "DEFAULT", "RESOURCE_NAME": "FAILED_LOGIN_ATTEMPTS", "LIMIT": "10"}
                ]
            }
        
        return config
    
    def extract_performance_metrics(self) -> pd.DataFrame:
        """Extrait les métriques de performance depuis Oracle ou fichiers mock"""
        if not self.config.USE_MOCK_DATA and self.connection:
            try:
                query = """
                SELECT 'SQL_STATS' as METRIC_TYPE, s.SQL_ID, s.SQL_TEXT, s.EXECUTIONS, 
                       s.ELAPSED_TIME/1000000 as ELAPSED_SECONDS, s.CPU_TIME/1000000 as CPU_SECONDS,
                       s.BUFFER_GETS, s.DISK_READS, s.ROWS_PROCESSED,
                       s.PARSING_SCHEMA_NAME as SCHEMA
                FROM V$SQLAREA s
                WHERE s.PARSING_SCHEMA_NAME NOT IN (
                          'SYS','SYSTEM','DBSNMP','ORDSYS','MDSYS',
                          'DVSYS','AUDSYS','XDB','GSMADMIN_INTERNAL',
                          'OUTLN','SYSBACKUP','SYSRAC'
                      )
                AND s.SQL_TEXT NOT LIKE 'SELECT % FROM V$%'
                AND s.SQL_TEXT NOT LIKE '%DBA_TAB_STATISTICS%'
                AND s.SQL_TEXT NOT LIKE '%DBA_IND_STATISTICS%'
                AND s.SQL_TEXT NOT LIKE '%DBMS_AQADM_SYS%'
                AND s.SQL_TEXT NOT LIKE '%/* Oracle Internal SQL */%'
                ORDER BY s.ELAPSED_TIME DESC
                FETCH FIRST 50 ROWS ONLY
                """
                return self._query_to_df(query)
            except Exception as e:
                print(f"⚠️ Erreur extraction perfs (Oracle): {e}. Fallback sur mock.")

        # Mode mock ou fallback
        df = self._load_csv("performance_metrics.csv")
        
        if df.empty:
            # Générer des données mock
            mock_data = []
            for i in range(1, 51):
                mock_data.append({
                    "METRIC_TYPE": "SQL_STATS",
                    "SQL_ID": f"SQL_{i:06d}",
                    "SQL_TEXT": f"SELECT * FROM TABLE_{i:03d} WHERE col = :1",
                    "EXECUTIONS": 50 + (i * 10),
                    "ELAPSED_SECONDS": 0.5 + (i * 0.1),
                    "CPU_SECONDS": 0.2 + (i * 0.05),
                    "BUFFER_GETS": 1000 + (i * 100),
                    "DISK_READS": i * 5,
                    "ROWS_PROCESSED": 100 + (i * 10)
                })
            df = pd.DataFrame(mock_data)
        
        return df

    def extract_system_events(self) -> pd.DataFrame:
        """Extrait les événements système depuis Oracle ou fichiers mock"""
        if not self.config.USE_MOCK_DATA and self.connection:
            try:
                query = """
                SELECT EVENT, TOTAL_WAITS, TIME_WAITED/100 as TIME_WAITED_SECONDS,
                       AVERAGE_WAIT/100 as AVG_WAIT_SECONDS
                FROM V$SYSTEM_EVENT
                WHERE WAIT_CLASS != 'Idle'
                ORDER BY TIME_WAITED DESC
                FETCH FIRST 20 ROWS ONLY
                """
                return self._query_to_df(query)
            except Exception as e:
                print(f"⚠️ Erreur extraction événements (Oracle): {e}. Fallback sur mock.")

        # Mode mock ou fallback
        df = self._load_csv("system_events.csv")
        
        if df.empty:
            # Générer des données mock
            events = [
                {"EVENT": "db file sequential read", "TOTAL_WAITS": 10000, "TIME_WAITED_SECONDS": 500.5, "AVG_WAIT_SECONDS": 0.05},
                {"EVENT": "db file scattered read", "TOTAL_WAITS": 5000, "TIME_WAITED_SECONDS": 250.2, "AVG_WAIT_SECONDS": 0.05},
                {"EVENT": "log file sync", "TOTAL_WAITS": 2000, "TIME_WAITED_SECONDS": 100.1, "AVG_WAIT_SECONDS": 0.05},
                {"EVENT": "CPU used by this session", "TOTAL_WAITS": 0, "TIME_WAITED_SECONDS": 1000.0, "AVG_WAIT_SECONDS": 0.0}
            ]
            df = pd.DataFrame(events)
        
        return df
    
    def extract_all(self, output_dir: str = "./data") -> Dict:
        """Extrait toutes les données (Oracle ou Mock)"""
        os.makedirs(output_dir, exist_ok=True)
        
        mode = "Oracle" if not self.config.USE_MOCK_DATA and self.connection else "Mock"
        results = {
            'timestamp': datetime.now().isoformat(),
            'extractions': {},
            'mode': mode
        }
        
        print(f"📊 Extraction des logs d'audit (mode {mode})...")
        audit_logs = self.extract_audit_logs()
        if not audit_logs.empty:
            audit_path = os.path.join(output_dir, "audit_logs.csv")
            audit_logs.to_csv(audit_path, index=False)
            results['extractions']['audit_logs'] = {
                'file': audit_path,
                'rows': len(audit_logs)
            }
            print(f"✅ {len(audit_logs)} logs extraits")
        
        print(f"📊 Extraction des plans d'exécution (mode {mode})...")
        execution_plans = self.extract_execution_plans()
        if not execution_plans.empty:
            plans_path = os.path.join(output_dir, "execution_plans.csv")
            execution_plans.to_csv(plans_path, index=False)
            results['extractions']['execution_plans'] = {
                'file': plans_path,
                'rows': len(execution_plans)
            }
            print(f"✅ {len(execution_plans)} plans extraits")
        
        print(f"📊 Extraction de la configuration de sécurité (mode {mode})...")
        security_config = self.extract_security_config()
        security_path = os.path.join(output_dir, "security_config.json")
        with open(security_path, 'w', encoding='utf-8') as f:
            json.dump(security_config, f, indent=2, default=str)
        results['extractions']['security_config'] = {
            'file': security_path,
            'users': len(security_config.get('users', [])),
            'roles': len(security_config.get('roles', []))
        }
        print(f"✅ Configuration sécurité extraite")
        
        print(f"📊 Extraction des métriques de performance (mode {mode})...")
        perf_metrics = self.extract_performance_metrics()
        if not perf_metrics.empty:
            perf_path = os.path.join(output_dir, "performance_metrics.csv")
            perf_metrics.to_csv(perf_path, index=False)
            results['extractions']['performance_metrics'] = {
                'file': perf_path,
                'rows': len(perf_metrics)
            }
            print(f"✅ {len(perf_metrics)} métriques extraites")
        
        print(f"📊 Extraction des événements système (mode {mode})...")
        system_events = self.extract_system_events()
        if not system_events.empty:
            events_path = os.path.join(output_dir, "system_events.csv")
            system_events.to_csv(events_path, index=False)
            results['extractions']['system_events'] = {
                'file': events_path,
                'rows': len(system_events)
            }
            print(f"✅ {len(system_events)} événements extraits")
        
        # Sauvegarder le rapport
        report_path = os.path.join(output_dir, "extraction_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n✅ Extraction complète (mode {mode})! Rapport: {report_path}")
        return results


def main():
    """Point d'entrée pour test"""
    extractor = OracleDataExtractor()
    
    if extractor.connect():
        try:
            extractor.extract_all()
        finally:
            extractor.disconnect()


if __name__ == "__main__":
    main()
