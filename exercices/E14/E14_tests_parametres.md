# E14 : tests paramétrés et authentifiés

**Jour 4, séquence 4.5. Binômes, 30 minutes.**

**Consigne** : tester `POST /v1/abonnes/{id}/souscriptions` avec 8 combinaisons, en un seul test écrit sous forme de gabarit (`Test Template`). Le jeton est obtenu une fois, en préparation de suite. Chaque cas crée son propre abonné et le supprime à la fin.

Combinaisons à couvrir : offre valide avec crédit suffisant, crédit exactement égal au prix, crédit inférieur d'un franc, crédit nul, offre inexistante, abonné suspendu, abonné résilié, offre la plus chère.
