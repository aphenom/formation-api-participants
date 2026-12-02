@echo off
rem Installe l'environnement de la formation dans un environnement virtuel .venv à la racine du dépôt.
rem Si un dossier wheelhouse est présent (clé USB), l'installation se fait sans connexion.
cd /d "%~dp0.."
py -3.12 -m venv .venv || python -m venv .venv
if exist wheelhouse (
  .venv\Scripts\python.exe -m pip install --no-index --find-links=wheelhouse -r requirements.txt
) else (
  .venv\Scripts\python.exe -m pip install -r requirements.txt
)
.venv\Scripts\python.exe -m robot --version
echo.
echo Pour utiliser l'environnement dans PowerShell : .venv\Scripts\Activate.ps1
echo Si PowerShell refuse : appeler directement .venv\Scripts\python.exe -m robot ...
