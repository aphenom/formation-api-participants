# E13 : automatiser le référentiel de tests

**Jour 4, séquence 4.3. Binômes, 75 minutes, puis 25 minutes de démonstration par deux binômes.**

**Point de départ** : la fiche de 12 cas de test manuels rédigée le jour 2 (E08).

**Consigne** : écrire un test automatisé par cas de la fiche, avec le même identifiant (CT01 à CT12). L'API fil rouge doit tourner.
- **Variante A** : partir d'un fichier vide.
- **Variante B** : partir de `exercices/E13/e13_depart_B.robot`. La session et les keywords métier sont fournis par `robot/resources/api_souscriptions.resource` ; 3 tests sont déjà écrits.

```powershell
python -m robot -d resultats --variablefile robot\env\local.py <votre fichier>.robot
```
