# E02 : lire et qualifier 12 échanges HTTP

**Consigne** (binômes, 20 min) : pour chaque échange, dire si la méthode, le statut et les en-têtes sont adaptés. Si ce n'est pas le cas, proposer la correction.

| N° | Requête | Réponse |
|---|---|---|
| 1 | GET /v1/offres | 200, Content-Type: application/json, une page d'offres |
| 2 | POST /v1/abonnes avec un abonné valide | 200, corps vide |
| 3 | GET /v1/abonnes/42 sans en-tête Authorization | 403 |
| 4 | DELETE /v1/abonnes/42 | 204, corps vide |
| 5 | GET /v1/supprimerAbonne?id=42 | 200 |
| 6 | POST /v1/abonnes/1/souscriptions avec une offre inexistante | 500 |
| 7 | GET /v1/abonnes/999, abonné inexistant | 200, corps {"erreur": "introuvable"} |
| 8 | PUT /v1/abonnes/42 avec seulement le champ nom | 200, les autres champs conservés |
| 9 | POST /v1/abonnes avec un numéro déjà attribué | 409, Content-Type: application/problem+json |
| 10 | 25e appel en une minute sur /v1/offres | 429, en-tête Retry-After: 35 |
| 11 | PATCH /v1/abonnes/42 avec {"statut": "suspendu"} | 200, abonné complet retourné |
| 12 | GET /v1/offres?limit=500 alors que le maximum est 50 | 200, 500 offres |
