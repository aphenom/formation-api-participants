# E05 : concevoir la ressource recharges

**Besoin** : un abonné recharge son compte de crédit (100 à 100 000 FCFA, par mobile money, carte prépayée ou en agence), consulte l'historique de ses recharges et peut annuler une recharge dans les 10 minutes.

**Consigne** (groupes mixtes, 45 min puis 25 min de relecture croisée) : produire un tableau endpoint, méthode, paramètres, statut de succès, erreurs possibles.
- Variante A : avec pagination et filtrage par période sur l'historique.
- Variante B : opérations de base et erreurs.


Correction :




| Endpoint | Méthode | Paramètres | Succès | Erreurs |
|---|---|---|---|---|
v1/abonnes/{id}/recharges | POST | corps : montant, moyen | 201  + Location | 401, 403, 404, 503, 409, 422
v1/abonnes/{id}/recharges | GET | offset, limit | 200 | 401, 403, 404, 422
v1/abonnes/{id}/recharges/{rid} | GET |  | 200 | 401, 403, 404
v1/abonnes/{id}/recharges/{rid} | DELETE |  | 200 | 401, 403, 404, 409