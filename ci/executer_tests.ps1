# Execution des tests en integration continue sur un agent Windows (Jenkins sur le poste formateur).
# Meme logique que executer_tests.sh.
# Python utilise : la variable d'environnement PYTHON (chemin complet de python.exe), definie dans Jenkins,
# sinon le python du PATH. Les paquets sont installes dans un environnement isole .venv-ci, propre au pipeline.
$ErrorActionPreference = "Continue"
$racine = Split-Path $PSScriptRoot -Parent
Set-Location $racine

$base = $env:PYTHON
if (-not $base) {
  $trouve = Get-Command python -ErrorAction SilentlyContinue
  if ($trouve) { $base = $trouve.Source }
}
if (-not $base -or -not (Test-Path $base)) {
  Write-Host "ERREUR : Python introuvable. Dans Jenkins, definir la variable PYTHON avec le chemin complet de python.exe."
  exit 2
}
Write-Host "Python utilise : $base"

$py = Join-Path $racine ".venv-ci\Scripts\python.exe"
if (-not (Test-Path $py)) { & $base -m venv .venv-ci }
& $py -m pip install --quiet -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "ERREUR : installation des paquets impossible (acces internet ou proxy ?)."; exit 2 }

$api = Start-Process -FilePath $py -ArgumentList "-m","uvicorn","main:app","--port","8000" `
  -WorkingDirectory (Join-Path $racine "api") -PassThru -WindowStyle Hidden
$pret = $false
for ($i = 0; $i -lt 20; $i++) {
  try { Invoke-WebRequest -UseBasicParsing http://localhost:8000/openapi.json | Out-Null; $pret = $true; break } catch { Start-Sleep 1 }
}
if (-not $pret) {
  Write-Host "ERREUR : l'API ne repond pas sur le port 8000 (port deja utilise ?)."
  if ($api) { Stop-Process -Id $api.Id -ErrorAction SilentlyContinue }
  exit 2
}

New-Item -ItemType Directory -Force resultats | Out-Null
& $py -m robot --outputdir resultats --output smoke.xml --report NONE --log NONE `
  --include smoke --variablefile robot/env/local.py robot/tests
if ($LASTEXITCODE -ne 0) {
  Write-Host "Smoke en echec : suite complete non lancee."
  & $py -m robot.rebot --outputdir resultats --output output.xml --xunit xunit.xml resultats/smoke.xml
  Stop-Process -Id $api.Id -ErrorAction SilentlyContinue
  exit 1
}
& $py -m robot --outputdir resultats --output complet.xml --report NONE --log NONE `
  --variablefile robot/env/local.py robot/tests
$code = $LASTEXITCODE
& $py -m robot.rebot --outputdir resultats --output output.xml --xunit xunit.xml `
  --name "Non-regression API Souscriptions" resultats/complet.xml
Stop-Process -Id $api.Id -ErrorAction SilentlyContinue
exit $code
