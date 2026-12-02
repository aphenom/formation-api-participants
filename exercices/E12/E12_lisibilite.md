# E12 : refactoriser une suite désordonnée

**Jour 3, séquence 3.5. Binômes, 45 minutes, puis 10 minutes de correction comparée.**

**Fichier de départ** : `robot/j3/e12_avant.robot`

**Consigne** : rendre la suite lisible par quelqu'un qui ne l'a pas écrite, sans changer ce qu'elle vérifie. Puis la passer à Robocop :

```powershell
robocop check --config robot\robocop.toml robot\j3\e12_avant.robot
```

Défauts à trouver dans la suite de départ :
- des noms de tests qui ne disent rien (`test1`, `test2`) ;
- un test qui vérifie plusieurs comportements à la fois ;
- une pause fixe (`Sleep 2s`) sans raison ;
- des vérifications par `Should Be True ${x}==4050`, au message d'échec illisible ;
- des répétitions qu'un keyword ou un gabarit supprimerait.
