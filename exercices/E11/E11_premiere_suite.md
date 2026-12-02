# E11 : première suite sur la librairie forfaits.py

**Jour 3, séquence 3.4. Individuel, 30 minutes.**

La librairie `robot/j3/forfaits.py` contient trois fonctions métier, qui deviennent automatiquement des keywords :

| Fonction Python | Keyword Robot Framework | Rôle |
|---|---|---|
| `normaliser_numero` | Normaliser Numero | « 07 00 00 00 01 » devient « +2250700000001 » ; erreur si le numéro est invalide |
| `calculer_prix` | Calculer Prix | Prix total avec remise de 0 à 50 % ; erreur au-delà |
| `convertir_volume_en_mo` | Convertir Volume En Mo | « 1,5 Go » devient 1536 |

**Consigne**
- **Variante A** : écrire une suite de 8 tests et 2 keywords personnalisés, qui couvre les cas normaux et les cas d'erreur.
- **Variante B** : compléter les 6 tests du fichier `robot/j3/e11_forfaits_variante_b.robot`, aux lignes marquées « A COMPLETER ».
