"""Tests pour RAG Setup"""
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.rag_setup import RAGSetup

def test_rag_setup_initialization():
    """Test l'initialisation du RAG"""
    rag = RAGSetup()
    assert rag is not None

@pytest.mark.slow
def test_rag_retrieve_context():
    """Test la récupération de contexte"""
    rag = RAGSetup()
    rag.initialize()
    
    contexts = rag.retrieve_context("index slow query", n_results=3)
    assert contexts is not None
    assert isinstance(contexts, list)

def test_rag_load_documents():
    """Test le chargement des documents"""
    rag = RAGSetup()
    documents = rag.load_oracle_documents()
    assert documents is not None
    assert len(documents) >= 15  # Au moins 15 documents

@pytest.mark.slow
def test_rag_setup_complete():
    """Test la configuration complète"""
    rag = RAGSetup()
    result = rag.setup()
    assert result is True

