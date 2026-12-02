@echo off
rem Lance l'API Souscriptions sur http://localhost:8000. Laisser cette fenêtre ouverte. Ctrl+C pour arrêter.
cd /d "%~dp0..\api"
python -m uvicorn main:app --port 8000
