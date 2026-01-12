"""Tests pour Anomaly Detector"""
import pytest
import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.anomaly_detector import AnomalyDetector

def test_anomaly_detector_initialization():
    """Test l'initialisation"""
    detector = AnomalyDetector()
    assert detector is not None

def test_anomaly_detector_load_logs():
    """Test le chargement des logs"""
    detector = AnomalyDetector()
    logs = detector.load_logs()
    # Peut être vide si le fichier n'existe pas
    assert isinstance(logs, list)

def test_anomaly_detector_detect():
    """Test la détection d'anomalie"""
    detector = AnomalyDetector()
    log = {
        "timestamp": "2024-01-15 23:45:00",
        "username": "SUSPECT",
        "action": "SELECT",
        "object": "SYS.USER$",
        "sql_text": "SELECT * FROM SYS.USER$ WHERE 1=1 OR '1'='1'"
    }
    result = detector.detect_anomaly(log)
    assert result is not None
    assert "classification" in result or "raw_response" in result

