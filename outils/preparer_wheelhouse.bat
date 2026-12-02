@echo off
rem À lancer la veille, avec connexion, sur un poste Windows 64 bits avec Python 3.12.
rem Télécharge tous les paquets dans le dossier wheelhouse, à copier sur la clé USB avec le dépôt.
cd /d "%~dp0.."
py -3.12 -m pip download -r requirements.txt -d wheelhouse
