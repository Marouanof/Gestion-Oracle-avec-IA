"""Module 5: Analyse d'Optimisation de Requêtes
Explique et optimise les requêtes lentes avec LLM
"""
import json
import os
import pandas as pd
from typing import Dict, List
from src.llm_engine import LLMEngine
from src.data_extractor import OracleDataExtractor

class QueryOptimizer:
    """Optimiseur de requêtes avec LLM"""
    
    def __init__(self):
        self.llm = LLMEngine()
        self.extractor = OracleDataExtractor()
        
    def load_slow_queries(self, csv_path: str = None) -> pd.DataFrame:
        """Charge les requêtes lentes"""
        if csv_path is None:
            csv_path = os.path.join("data", "execution_plans.csv")
        
        if os.path.exists(csv_path):
            # Lire le CSV en gérant les virgules dans les champs SQL_TEXT
            return pd.read_csv(csv_path, quotechar='"', escapechar='\\', on_bad_lines='skip')
        else:
            # Extraire depuis Oracle
            if self.extractor.connect():
                try:
                    df = self.extractor.extract_execution_plans()
                    data_dir = "data"
                    os.makedirs(data_dir, exist_ok=True)
                    df.to_csv(csv_path, index=False)
                    return df
                finally:
                    self.extractor.disconnect()
            return pd.DataFrame()
    
    def analyze_query_plan(self, sql_query: str, plan: str) -> Dict:
        """Analyse un plan d'exécution"""
        result = self.llm.analyze_query(sql_query, plan)
        return result
    
    def optimize_query(self, sql_query: str, plan: str) -> Dict:
        """Propose des optimisations"""
        result = self.llm.optimize_query(sql_query, plan)
        return result
    
    def analyze_slow_queries(self, limit: int = 10) -> List[Dict]:
        """Analyse les requêtes lentes"""
        print("🔍 Analyse des requêtes lentes...")
        
        df = self.load_slow_queries()
        if df.empty:
            print("⚠️  Aucune donnée disponible")
            return []
        
        # Grouper par SQL_ID pour avoir requête + plan
        results = []
        sql_ids = df['SQL_ID'].unique()[:limit]
        
        for sql_id in sql_ids:
            sql_data = df[df['SQL_ID'] == sql_id].iloc[0]
            sql_text = sql_data.get('SQL_TEXT', '')
            
            # Construire le plan d'exécution
            plan_rows = df[df['SQL_ID'] == sql_id]
            plan = "\n".join([
                f"{row.get('OPERATION', '')} {row.get('OPTIONS', '')} "
                f"(Cost: {row.get('COST', 'N/A')}, Cardinality: {row.get('CARDINALITY', 'N/A')})"
                for _, row in plan_rows.iterrows()
            ])
            
            print(f"  📊 Analyse SQL_ID: {sql_id[:10]}...")
            
            # Analyser
            analysis = self.analyze_query_plan(sql_text[:500], plan[:1000])
            
            # Optimiser
            optimization = self.optimize_query(sql_text[:500], plan[:1000])
            
            # Extraire les valeurs numériques
            executions = sql_data.get('EXECUTIONS', 0)
            elapsed_time = sql_data.get('ELAPSED_TIME', 0)
            cpu_time = sql_data.get('CPU_TIME', 0)
            buffer_gets = sql_data.get('BUFFER_GETS', 0)
            disk_reads = sql_data.get('DISK_READS', 0)
            
            results.append({
                "sql_id": sql_id,
                "sql_text": sql_text[:200],
                "executions": int(executions) if executions else 0,
                "elapsed_time": int(elapsed_time) if elapsed_time else 0,
                "cpu_time": int(cpu_time) if cpu_time else 0,
                "buffer_gets": int(buffer_gets) if buffer_gets else 0,
                "disk_reads": int(disk_reads) if disk_reads else 0,
                "analysis": analysis,
                "optimization": optimization
            })
        
        # Sauvegarder
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        report_path = os.path.join(data_dir, "query_optimization_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"✅ {len(results)} requêtes analysées")
        print(f"📄 Rapport: {report_path}")
        
        return results


def main():
    """Point d'entrée pour test"""
    optimizer = QueryOptimizer()
    
    # Test avec une requête exemple
    test_sql = "SELECT * FROM users WHERE email = 'test@example.com'"
    test_plan = """
    TABLE ACCESS FULL USERS (Cost: 1000, Cardinality: 1000000)
    """
    
    print("🧪 Test d'analyse...")
    analysis = optimizer.analyze_query_plan(test_sql, test_plan)
    print(f"✅ Analyse: {json.dumps(analysis, indent=2)[:200]}...")
    
    optimization = optimizer.optimize_query(test_sql, test_plan)
    print(f"✅ Optimisation: {json.dumps(optimization, indent=2)[:200]}...")


if __name__ == "__main__":
    main()

