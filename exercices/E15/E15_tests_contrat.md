# E15 : tests de contrat et tag smoke

**Jour 4, séquence 4.6. Binômes, 20 minutes.**

**Consigne**
1. Ajouter des tests qui vérifient que les réponses de l'API respectent son contrat OpenAPI, avec la librairie fournie `robot/libraries/ContractLibrary.py`.
2. Marquer d'un tag `smoke` les 4 ou 5 tests les plus critiques de vos suites.
3. Exécuter le smoke, puis la suite complète, puis fusionner les deux résultats :

```powershell
python -m robot -d run_smoke -i smoke --variablefile robot\env\local.py robot\tests
python -m robot -d run_complet --variablefile robot\env\local.py robot\tests
python -m robot.rebot -d fusion run_smoke\output.xml run_complet\output.xml
```
