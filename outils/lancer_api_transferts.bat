@echo off
rem Cas final E17, variante B : API avec l'implémentation de référence des transferts.
cd /d "%~dp0..\api"
set ACTIVER_TRANSFERTS=1
python -m uvicorn main:app --port 8000
