#!/usr/bin/env bash
# Exécution des tests en intégration continue (agents Linux : GitLab CI, Azure DevOps).
# 1. démarre l'API, 2. attend qu'elle réponde, 3. lance le smoke puis la suite complète, 4. fusionne les rapports.
set -u
cd "$(dirname "$0")/.."
python -m pip install --quiet -r requirements.txt

(cd api && exec python -m uvicorn main:app --port 8000 > ../api.log 2>&1) &
API_PID=$!
trap 'kill $API_PID 2>/dev/null' EXIT
for _ in $(seq 1 20); do
  curl -s -o /dev/null http://localhost:8000/openapi.json && break
  sleep 1
done

mkdir -p resultats
# Le smoke d'abord : s'il échoue, inutile de lancer la suite complète.
python -m robot --outputdir resultats --output smoke.xml --report NONE --log NONE \
  --include smoke --variablefile robot/env/local.py robot/tests
if [ $? -ne 0 ]; then
  echo "Smoke en échec : suite complète non lancée."
  python -m robot.rebot --outputdir resultats --xunit xunit.xml resultats/smoke.xml
  exit 1
fi
python -m robot --outputdir resultats --output complet.xml --report NONE --log NONE \
  --variablefile robot/env/local.py robot/tests
CODE=$?
# Un seul rapport lisible et un fichier xUnit pour l'outil de CI.
python -m robot.rebot --outputdir resultats --output output.xml --xunit xunit.xml \
  --name "Non-regression API Souscriptions" resultats/complet.xml
exit $CODE
