# E03 : premiers appels à l'API fil rouge avec curl.exe

**Consigne** (individuel, 15 min) : l'API tourne sur votre poste (http://localhost:8000). Dans PowerShell, exécutez les 5 appels et notez le statut obtenu. Variante B : faire les mêmes appels depuis http://localhost:8000/docs.

> Sous Windows PowerShell 5.1, `curl` est un alias d'une autre commande. Tapez toujours `curl.exe`.
> PowerShell 5.1 retire les guillemets d'un JSON passé en ligne de commande : on passe le corps par un fichier (`-d "@fichier.json"`).

```powershell
# 1. Le catalogue, avec la clé d'API
curl.exe -i -H "X-API-Key: cle-demo-001" "http://localhost:8000/v1/offres?type=data&limit=3"

# 2. Le catalogue sans clé
curl.exe -i http://localhost:8000/v1/offres

# 3. Obtenir un jeton et le garder dans une variable
$jeton = (curl.exe -s -d grant_type=client_credentials -d client_id=appli-partenaire -d client_secret=secret-partenaire http://localhost:8000/v1/token | ConvertFrom-Json).access_token

# 4. Lire l'abonné 1 avec le jeton
curl.exe -i -H "Authorization: Bearer $jeton" http://localhost:8000/v1/abonnes/1

# 5. Souscrire l'offre 2 pour l'abonné 1 (le fichier souscription.json est dans ce dossier)
curl.exe -i -H "Authorization: Bearer $jeton" -H "Content-Type: application/json" -d "@souscription.json" http://localhost:8000/v1/abonnes/1/souscriptions
```
