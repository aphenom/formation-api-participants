# Contrôle d'un poste participant. Chaque ligne doit afficher OK.
function Test-Etape($nom, $bloc) { try { & $bloc | Out-Null; Write-Host "OK      $nom" } catch { Write-Host "ECHEC   $nom : $_" -ForegroundColor Red } }
$py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "python" }
Test-Etape "Python 3.12"            { if (-not ((& $py --version) -match "3\.12")) { throw (& $py --version) } }
Test-Etape "Robot Framework 7.5"    { if (-not ((& $py -m robot --version) -match "7\.5")) { throw "version inattendue" } }
Test-Etape "RequestsLibrary"        { & $py -c "import RequestsLibrary"; if ($LASTEXITCODE) { throw "absente" } }
Test-Etape "curl.exe"               { curl.exe --version }
Test-Etape "API sur le port 8000"   { Invoke-WebRequest -UseBasicParsing http://localhost:8000/openapi.json }
