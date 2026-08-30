"""Fixtures pytest : rendent les tests rapides et hors-ligne.

- Force le mode mock du LLM (aucun appel reseau Groq/OpenAI/Ollama).
- Desactive la recuperation du contexte RAG (pas de telechargement
  du modele d'embedding, pas de ChromaDB) pendant les tests.
"""
import os
import sys

os.environ["GROQ_API_KEY"] = ""
os.environ["USE_MOCK_DATA"] = "True"

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import pytest


@pytest.fixture(autouse=True)
def _mode_test_rapide(monkeypatch):
    """Desactive RAG et reseau pour garder les tests rapides."""
    from src.llm_engine import RAGSetup

    monkeypatch.setattr(
        RAGSetup, "retrieve_context", lambda self, query, n_results=5: []
    )