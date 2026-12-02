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
