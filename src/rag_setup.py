"""Module 2: RAG & Vector Database Setup
Crée la base de connaissances pour le LLM avec ChromaDB
"""
import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from src.config import Config

class RAGSetup:
    """Configuration RAG avec ChromaDB"""
    
    def __init__(self):
        self.config = Config()
        self.client = None
        self.collection = None
        self.embedder = None
        
    def initialize(self):
        """Initialise ChromaDB et le modèle d'embedding"""
        # Initialiser ChromaDB
        os.makedirs(self.config.CHROMA_DB_PATH, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=self.config.CHROMA_DB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Créer ou récupérer la collection
        self.collection = self.client.get_or_create_collection(
            name="oracle_knowledge_base",
            metadata={"description": "Base de connaissances Oracle pour RAG"}
        )
        
        # Initialiser le modèle d'embedding (local, gratuit)
        print("📚 Chargement du modèle d'embedding...")
        try:
            # Si le modèle est déjà en cache local, pas de requête réseau
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2', local_files_only=True)
        except Exception:
            # Sinon téléchargement depuis HuggingFace (une seule fois)
            print("… Modèle non trouvé en cache, téléchargement depuis HuggingFace...")
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Modèle d'embedding chargé")
        
    def load_oracle_documents(self) -> List[Dict]:
        """Charge les documents Oracle de référence"""
        documents = [
            {
                "id": "doc_001",
                "content": """
                Oracle Query Optimization Best Practices:
                1. Use indexes on frequently queried columns
                2. Avoid full table scans on large tables
                3. Use hints like /*+ INDEX(table_name index_name) */ when needed
                4. Analyze tables regularly with DBMS_STATS
                5. Use EXPLAIN PLAN to understand query execution
                6. Consider partitioning for large tables
                7. Use bind variables to avoid hard parsing
                8. Monitor V$SQLSTATS for slow queries
                """,
                "metadata": {"type": "optimization", "topic": "query_tuning"}
            },
            {
                "id": "doc_002",
                "content": """
                Oracle Index Optimization:
                - Create indexes on foreign keys
                - Use composite indexes for multi-column queries
                - Avoid too many indexes (slows INSERT/UPDATE)
                - Monitor index usage with V$OBJECT_USAGE
                - Rebuild fragmented indexes: ALTER INDEX idx_name REBUILD
                - Use bitmap indexes for low-cardinality columns
                """,
                "metadata": {"type": "optimization", "topic": "indexes"}
            },
            {
                "id": "doc_003",
                "content": """
                Oracle Security Best Practices:
                1. Principle of least privilege - grant minimum necessary permissions
                2. Regular audit of user privileges with DBA_SYS_PRIVS
                3. Use strong password policies in profiles
                4. Enable auditing for sensitive operations
                5. Review DBA_ROLES regularly
                6. Monitor DBA_AUDIT_TRAIL for suspicious activities
                7. Lock unused accounts
                8. Use roles instead of direct grants
                """,
                "metadata": {"type": "security", "topic": "best_practices"}
            },
            {
                "id": "doc_004",
                "content": """
                Oracle Security Risks to Detect:
                - Users with DBA role unnecessarily
                - Excessive system privileges (CREATE ANY, DROP ANY)
                - Weak password policies (no expiration, simple passwords)
                - Inactive accounts with high privileges
                - Direct object grants bypassing roles
                - Missing audit trails on sensitive tables
                """,
                "metadata": {"type": "security", "topic": "risk_detection"}
            },
            {
                "id": "doc_005",
                "content": """
                Oracle Anomaly Detection Patterns:
                1. Unusual login times (outside business hours)
                2. Privilege escalation attempts
                3. Access to sensitive data (SELECT on SYS tables)
                4. DDL operations on production (DROP, ALTER)
                5. SQL injection patterns: ' OR '1'='1
                6. Multiple failed login attempts
                7. Unusual data access volumes
                8. Cross-schema access patterns
                """,
                "metadata": {"type": "anomaly", "topic": "detection_patterns"}
            },
            {
                "id": "doc_006",
                "content": """
                Oracle Backup Strategies:
                - Full backup: Complete database backup (RMAN BACKUP DATABASE)
                - Incremental backup: Only changed blocks since last backup
                - Differential backup: Changed blocks since last full backup
                - Archive log backup: For point-in-time recovery
                - Frequency depends on RPO (Recovery Point Objective)
                - Retention based on business requirements
                """,
                "metadata": {"type": "backup", "topic": "strategies"}
            },
            {
                "id": "doc_007",
                "content": """
                RMAN Backup Commands:
                - Full backup: BACKUP DATABASE PLUS ARCHIVELOG;
                - Incremental: BACKUP INCREMENTAL LEVEL 1 DATABASE;
                - Tablespace: BACKUP TABLESPACE users;
                - Datafile: BACKUP DATAFILE '/path/to/file.dbf';
                - Archive logs: BACKUP ARCHIVELOG ALL;
                - Validate: BACKUP VALIDATE DATABASE;
                """,
                "metadata": {"type": "backup", "topic": "rman_commands"}
            },
            {
                "id": "doc_008",
                "content": """
                Oracle Recovery Scenarios:
                1. Full database recovery: RESTORE DATABASE; RECOVER DATABASE;
                2. Point-in-time recovery: RECOVER DATABASE UNTIL TIME '2024-01-15 14:00:00';
                3. Table recovery: Use Flashback Table or Data Pump import
                4. Datafile recovery: RESTORE DATAFILE; RECOVER DATAFILE;
                5. Tablespace recovery: RESTORE TABLESPACE; RECOVER TABLESPACE;
                """,
                "metadata": {"type": "recovery", "topic": "scenarios"}
            },
            {
                "id": "doc_009",
                "content": """
                Oracle Performance Monitoring:
                - V$SQLSTATS: Slow queries and execution statistics
                - V$SYSTEM_EVENT: Wait events and bottlenecks
                - V$SQL_PLAN: Execution plans
                - V$SESSION: Active sessions
                - AWR (Automatic Workload Repository) reports
                - ADDM (Automatic Database Diagnostic Monitor)
                """,
                "metadata": {"type": "performance", "topic": "monitoring"}
            },
            {
                "id": "doc_010",
                "content": """
                Oracle Execution Plan Analysis:
                - Full table scan: High cost, slow for large tables
                - Index scan: Fast, low cost
                - Nested loop join: Good for small datasets
                - Hash join: Good for large datasets
                - Sort operations: Can be expensive
                - Look for high cardinality estimates vs actual rows
                """,
                "metadata": {"type": "optimization", "topic": "execution_plans"}
            },
            {
                "id": "doc_011",
                "content": """
                SQL Injection Detection in Oracle:
                - Patterns: ' OR '1'='1, UNION SELECT, --, /* */
                - Unusual concatenation in WHERE clauses
                - Dynamic SQL with user input
                - Multiple failed queries followed by success
                - Access to system tables (SYS.USER$, DBA_USERS)
                """,
                "metadata": {"type": "security", "topic": "sql_injection"}
            },
            {
                "id": "doc_012",
                "content": """
                Oracle Privilege Escalation Detection:
                - User granted DBA role unexpectedly
                - Direct system privilege grants
                - Role grants to PUBLIC
                - Privileges on sensitive objects (SYS schema)
                - Changes in DBA_SYS_PRIVS or DBA_ROLE_PRIVS
                """,
                "metadata": {"type": "security", "topic": "privilege_escalation"}
            },
            {
                "id": "doc_013",
                "content": """
                Oracle Backup Frequency Guidelines:
                - Critical 24/7: Hourly incremental + daily full
                - Production business hours: Daily full + hourly incremental
                - Development: Daily full backup
                - Archive logs: Continuous or every 15 minutes
                - Retention: 30 days minimum for production
                """,
                "metadata": {"type": "backup", "topic": "frequency"}
            },
            {
                "id": "doc_014",
                "content": """
                Oracle RPO and RTO:
                - RPO (Recovery Point Objective): Maximum acceptable data loss
                  - Zero RPO: Continuous backup (Data Guard)
                  - Low RPO: Hourly backups
                  - Standard RPO: Daily backups
                - RTO (Recovery Time Objective): Maximum acceptable downtime
                  - Zero RTO: Standby database
                  - Low RTO: < 1 hour
                  - Standard RTO: < 24 hours
                """,
                "metadata": {"type": "backup", "topic": "rpo_rto"}
            },
            {
                "id": "doc_015",
                "content": """
                Oracle Query Hints:
                - /*+ INDEX(table_name index_name) */: Force index usage
                - /*+ FULL(table_name) */: Force full table scan
                - /*+ PARALLEL(table_name, 4) */: Use parallel execution
                - /*+ FIRST_ROWS(n) */: Optimize for first n rows
                - /*+ ALL_ROWS */: Optimize for all rows
                - Use hints sparingly, prefer query rewrite
                """,
                "metadata": {"type": "optimization", "topic": "hints"}
            },
            {
                "id": "doc_016",
                "content": """
                Oracle Table Partitioning:
                - Range partitioning: By date ranges
                - Hash partitioning: Distribute data evenly
                - List partitioning: By discrete values
                - Composite partitioning: Multiple strategies
                - Benefits: Faster queries, easier maintenance
                - Use for tables > 2GB or with clear partition key
                """,
                "metadata": {"type": "optimization", "topic": "partitioning"}
            },
            {
                "id": "doc_017",
                "content": """
                Oracle Audit Trail Analysis:
                - DBA_AUDIT_TRAIL: All audit records
                - Monitor: Login failures, privilege changes, DDL operations
                - Alert on: Unusual access patterns, off-hours activity
                - Review: Regular audit reports (weekly/monthly)
                - Retention: Based on compliance requirements
                """,
                "metadata": {"type": "security", "topic": "audit_trail"}
            },
            {
                "id": "doc_018",
                "content": """
                Oracle Recovery Time Estimation:
                - Full restore: 1-4 hours (depends on size)
                - Point-in-time: 2-6 hours (needs archive logs)
                - Table recovery: 30 minutes - 2 hours
                - Datafile recovery: 1-3 hours
                - Factors: Backup location, network speed, database size
                """,
                "metadata": {"type": "recovery", "topic": "time_estimation"}
            },
            {
                "id": "doc_019",
                "content": """
                Oracle Cost-Based Optimizer:
                - Uses statistics from DBMS_STATS
                - Analyzes execution plans for lowest cost
                - Cost = CPU cost + I/O cost
                - Update statistics: EXEC DBMS_STATS.GATHER_TABLE_STATS('SCHEMA', 'TABLE');
                - Outdated stats lead to poor plans
                """,
                "metadata": {"type": "optimization", "topic": "optimizer"}
            },
            {
                "id": "doc_020",
                "content": """
                Oracle Flashback Technology:
                - Flashback Query: SELECT * FROM table AS OF TIMESTAMP...
                - Flashback Table: FLASHBACK TABLE table TO TIMESTAMP...
                - Flashback Database: Recover entire database to point in time
                - Requires: Flashback logs and sufficient retention
                - Faster than RMAN for recent changes
                """,
                "metadata": {"type": "recovery", "topic": "flashback"}
            }
        ]
        return documents
    
    def add_documents(self, documents: List[Dict] = None):
        """Ajoute les documents à ChromaDB"""
        if documents is None:
            documents = self.load_oracle_documents()
        
        print(f"📚 Ajout de {len(documents)} documents à ChromaDB...")
        
        # Extraire les contenus, IDs et métadonnées
        ids = [doc["id"] for doc in documents]
        contents = [doc["content"].strip() for doc in documents]
        metadatas = [doc.get("metadata", {}) for doc in documents]
        
        # Ajouter à la collection
        self.collection.add(
            ids=ids,
            documents=contents,
            metadatas=metadatas
        )
        
        print(f"✅ {len(documents)} documents ajoutés à la base de connaissances")
    
    def retrieve_context(self, query: str, n_results: int = 5) -> List[Dict]:
        """Récupère les documents pertinents pour une requête"""
        if self.collection is None:
            self.initialize()
        
        # Recherche dans ChromaDB
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # Formater les résultats
        contexts = []
        if results['documents'] and len(results['documents'][0]) > 0:
            for i, doc in enumerate(results['documents'][0]):
                contexts.append({
                    "content": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else None
                })
        
        return contexts
    
    def setup(self):
        """Configuration complète du RAG"""
        print("🚀 Configuration RAG...")
        self.initialize()
        
        # Vérifier si des documents existent déjà
        count = self.collection.count()
        if count == 0:
            self.add_documents()
        else:
            print(f"ℹ️  {count} documents déjà présents dans la base")
        
        # Test de récupération
        test_query = "index slow query optimization"
        contexts = self.retrieve_context(test_query)
        print(f"\n✅ Test RAG: '{test_query}' → {len(contexts)} documents trouvés")
        
        return True


def main():
    """Point d'entrée pour test"""
    rag = RAGSetup()
    rag.setup()
    
    # Test de récupération
    print("\n📖 Test de récupération:")
    test_queries = [
        "How to optimize slow queries?",
        "What are security risks?",
        "How to backup database?",
        "How to detect SQL injection?"
    ]
    
    for query in test_queries:
        contexts = rag.retrieve_context(query, n_results=3)
        print(f"\nQuery: {query}")
        print(f"Found {len(contexts)} relevant documents")
        for ctx in contexts:
            print(f"  - {ctx['metadata'].get('topic', 'unknown')}: {ctx['content'][:100]}...")


if __name__ == "__main__":
    main()

