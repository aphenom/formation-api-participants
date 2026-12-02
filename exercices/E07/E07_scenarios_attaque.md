# E07 : six scénarios d'attaque contre l'API fil rouge

**Consigne** (binômes, 20 min) : exécuter chaque scénario dans PowerShell, noter le statut attendu avant d'exécuter, puis le statut obtenu.

```powershell
$base = "http://localhost:8000"
function Jeton($id, $secret) { (curl.exe -s -d grant_type=client_credentials -d client_id=$id -d client_secret=$secret "$base/v1/token" | ConvertFrom-Json).access_token }

# S1. Appel sans jeton
curl.exe -i "$base/v1/abonnes/1"

# S2. Jeton en lecture seule qui tente de souscrire
$lecture = Jeton "appli-lecture" "secret-lecture"
curl.exe -i -H "Authorization: Bearer $lecture" -H "Content-Type: application/json" -d "@..\E03\souscription.json" "$base/v1/abonnes/1/souscriptions"

# S3. Le client de l'abonné 1 lit les souscriptions de l'abonné 2
$abonne1 = Jeton "appli-abonne-1" "secret-abonne-1"
curl.exe -i -H "Authorization: Bearer $abonne1" "$base/v1/abonnes/2/souscriptions"

# S4. Plus de 20 requêtes par minute sur le catalogue
1..22 | ForEach-Object { curl.exe -s -o NUL -w "%{http_code} " -H "X-API-Key: cle-demo-002" "$base/v1/offres" }

# S5. Jeton expiré (ce client reçoit des jetons valables 5 secondes)
$court = Jeton "appli-expiration" "secret-expiration"
Start-Sleep -Seconds 6
curl.exe -i -H "Authorization: Bearer $court" "$base/v1/abonnes/1"

# S6. Clé d'API passée dans l'URL
curl.exe -i "$base/v1/offres?api_key=cle-demo-001"
```
