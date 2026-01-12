"""Tests pour Security Audit"""
import pytest
import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.security_audit import SecurityAudit

def test_security_audit_initialization():
    """Test l'initialisation"""
    auditor = SecurityAudit()
    assert auditor is not None

def test_security_audit_load_config():
    """Test le chargement de configuration"""
    auditor = SecurityAudit()
    # Créer un fichier de test
    test_config = {
        "users": [{"username": "TEST", "account_status": "OPEN"}],
        "roles": [{"role": "TEST_ROLE"}],
        "system_privileges": []
    }
    
    os.makedirs("./data", exist_ok=True)
    with open("./data/test_security_config.json", 'w') as f:
        json.dump(test_config, f)
    
    config = auditor.load_security_config("./data/test_security_config.json")
    assert config is not None
    assert "users" in config

def test_security_audit_users_roles():
    """Test l'audit utilisateurs et rôles"""
    auditor = SecurityAudit()
    config = {
        "users": [{"username": "TEST", "account_status": "OPEN"}],
        "roles": [{"role": "TEST_ROLE"}]
    }
    result = auditor.audit_users_and_roles(config)
    assert result is not None

