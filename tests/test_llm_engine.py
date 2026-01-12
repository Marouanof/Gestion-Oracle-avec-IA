"""Tests pour LLM Engine"""
import pytest
import sys
import os

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.llm_engine import LLMEngine

def test_llm_engine_initialization():
    """Test l'initialisation du LLM Engine"""
    engine = LLMEngine()
    assert engine is not None
    assert engine.provider is not None

def test_llm_engine_generate():
    """Test la génération de texte"""
    engine = LLMEngine()
    response = engine.generate("Test prompt")
    assert response is not None
    assert len(response) > 0

def test_llm_engine_analyze_query():
    """Test l'analyse de requête"""
    engine = LLMEngine()
    result = engine.analyze_query(
        "SELECT * FROM users",
        "TABLE ACCESS FULL USERS"
    )
    assert result is not None

def test_llm_engine_assess_security():
    """Test l'évaluation de sécurité"""
    engine = LLMEngine()
    config = {"users": [{"username": "TEST", "account_status": "OPEN"}]}
    result = engine.assess_security(config)
    assert result is not None

def test_llm_engine_detect_anomaly():
    """Test la détection d'anomalie"""
    engine = LLMEngine()
    log = {
        "timestamp": "2024-01-15 10:00:00",
        "username": "USER1",
        "action": "SELECT",
        "object": "EMPLOYEES"
    }
    result = engine.detect_anomaly(log)
    assert result is not None
    assert "classification" in result or "raw_response" in result

