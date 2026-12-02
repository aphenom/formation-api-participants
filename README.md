# Formation Développement API et Robot Framework

Dépôt de travail des participants. TestPro, pour Orange Côte d'Ivoire.

L'API Souscriptions est **fictive** : données inventées, aucun lien avec un système réel d'opérateur.

## Démarrage (Windows, PowerShell, depuis ce dossier)

```powershell
outils\installer_poste.bat                 # environnement .venv et paquets aux versions figées
.venv\Scripts\Activate.ps1                 # ou appeler directement .venv\Scripts\python.exe
outils\lancer_api.bat                      # dans une seconde fenêtre, à laisser ouverte
powershell -File outils\verifier_poste.ps1 # chaque ligne doit afficher OK
```

Documentation interactive de l'API : http://localhost:8000/docs

## Arborescence

| Dossier | Contenu |
|---|---|
| api/ | L'API fil rouge, à lancer, pas à modifier (sauf cas final, variante A) |
| exercices/ | Une fiche par exercice, E01 à E17 |
| robot/resources/ | Keywords partagés : jeton, sessions, souscriptions |
| robot/libraries/ | ContractLibrary.py, pour les tests de contrat (E15) |
| robot/env/ | Un fichier de variables par environnement |
| robot/j3/ | Fichiers de départ du jour 3 |
| robot/tests/ | Vos suites des jours 4 et 5 |
| ci/ | Modèles de pipelines Jenkins, GitLab CI, Azure DevOps |
| outils/ | Installation et lancement de l'API |

## Identifiants de formation

| Client OAuth2 | Secret | Usage |
|---|---|---|
| appli-partenaire | secret-partenaire | Toutes les portées métier |
| appli-lecture | secret-lecture | Lecture seule |
| appli-abonne-1 | secret-abonne-1 | Lié à l'abonné 1 |
| appli-expiration | secret-expiration | Jetons de 5 secondes |
| appli-admin | secret-admin | Réinitialisation des données |

Clés d'API : `cle-demo-001`, `cle-demo-002`. Limite : 20 requêtes par minute et par clé sur /v1/offres.

## Lancer l'API dans un autre mode

| Commande | Usage |
|---|---|
| outils\lancer_api.bat | Mode normal, toute la semaine |
| outils\lancer_api_transferts.bat | Cas final E17, variante B |

## Exécuter vos tests

```powershell
python -m robot -d resultats --variablefile robot\env\local.py robot\tests
```

Les scripts du dossier ci/ exécutent les suites de robot/tests : ils échouent tant que vous n'y avez pas placé de tests.
