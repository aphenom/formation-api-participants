# E04 : revue de conception, 10 endpoints défectueux

**Consigne** (binômes, 25 min) : pour chaque endpoint, nommer le défaut et proposer la version corrigée.

| N° | Endpoint proposé |
|---|---|
| 1 | POST /v1/creerAbonne |
| 2 | GET /v1/abonne/42 |
| 3 | GET /v1/abonnes/42/souscriptions/7/offre/3/details |
| 4 | POST /v1/abonnes/42/supprimer |
| 5 | GET /v1/abonnes?page=all |
| 6 | GET /v1/Abonnes/42/Souscriptions |
| 7 | GET /v1/abonnes/42 répond `{"code": 1, "data": null, "msg": "KO"}` quand l'abonné n'existe pas |
| 8 | GET /v1/offres/getByType/data |
| 9 | Passage en v2 : le champ msisdn devient numero dans /v1/abonnes |
| 10 | GET /v1/abonnes/42?cle=cle-demo-001 |
