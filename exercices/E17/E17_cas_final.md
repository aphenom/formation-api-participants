# E17 : cas pratique final, transferts de crédit

**Besoin** : l'API Souscriptions doit permettre à un abonné de transférer du crédit à un autre abonné.

Règles métier :
- montant minimum 100 FCFA, maximum 5 000 FCFA par transfert ;
- 20 000 FCFA cumulés par jour et par émetteur ;
- l'émetteur et le destinataire doivent être actifs ;
- pas de transfert vers soi-même ;
- un transfert ne peut pas être annulé ;
- l'émetteur consulte l'historique de ses transferts.

**Livrables par équipe**
1. La conception des endpoints (tableau du module 3).
2. Le contrat OpenAPI de la ressource, validé.
3. Variante A : l'implémentation dans api/main.py. Variante B : lancer l'API avec ACTIVER_TRANSFERTS=1 et tester votre contrat contre l'implémentation de référence ; les écarts entre votre contrat et la référence sont un résultat à présenter.
4. Une suite Robot Framework : cas positifs, négatifs, authentification, au moins un test de contrat.
5. La ligne de commande d'exécution et un fichier de pipeline (Jenkins, GitLab CI ou Azure DevOps).
6. Le rapport d'exécution et 3 recommandations.

**Restitution** : 10 minutes, chaque membre présente une partie. Grille de notation : voir le conducteur, section Évaluation.
