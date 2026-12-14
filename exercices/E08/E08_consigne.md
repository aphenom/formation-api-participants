# E08 : fiche de 12 cas de test manuels sur /souscriptions

**Jour 2, séquence 2.6. Binômes, 30 minutes.**

**Consigne** : rédiger 12 cas de test sur les souscriptions, positifs et négatifs, puis les exécuter à la main (curl.exe ou Swagger UI) et noter le résultat obtenu.

Pour chaque cas : un identifiant (CT01 à CT12), les préconditions, la requête, et le résultat attendu écrit **avant** l'exécution (statut HTTP et au moins un champ ou un code d'erreur).

Données de départ de l'API (réinitialisées à chaque redémarrage) :

| Abonné | Statut | Crédit |
|---|---|---|
| 1 | actif | 12 000 FCFA |
| 2 | actif | 3 000 FCFA |
| 3 | résilié | 5 000 FCFA |
| 4 | actif | 150 FCFA |
| 5 | actif | 50 000 FCFA |

L'offre 2 (Pass Semaine 2 Go) coûte 1 000 FCFA. Les identifiants de connexion sont dans le README.

Gardez cette fiche : elle sera automatisée le jour 4.

Jeton partenaire
GET /v1/abonnes/1/souscriptions
200

|Cas|Préconditions|Requetes|Resultats attendus|
|---|---|---|---|---|
|CT01 | Jeton partenaire | GET /v1/abonnes/1/souscriptions | 200|
|CT02 | Jeton partenaire, Abonné 2 | POST /v1/abonnes/2/souscriptions {"offre_id":2} | 201, Location sur l'offre créée, avec solde réduit|
| CT03 | Jeton partenaire, Abonne 4 (Abonne actif avec solde insuffisant) | POST /v1/abonnes/4/souscriptions {"offre_id":2} | 409, crédit insuffisant |


lister les souscriptions d'un abonné existant - succes
1 abonné actif et connecté avec un solde suffisant souscris à une offre existante - succes
1 abonné actif avec solde insuffisant souscris à une offre existante - echec
1 abonné resilié souscris à une offre existante - echec
1 abonné connecté tente de souscrire pour un autre abonné - echec
1 abonné en lecture seul tente de souscrire - echec
souscription pour un abonné inexistant - echec
donnés invalide - echec
corps de l'offre vide - echec
souscription offre inexistante - echec 
non connecté lister les souscriptions d'un abonné - echec
lister les d'un abonné non existant - echec



