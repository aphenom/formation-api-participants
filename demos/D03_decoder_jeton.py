"""D03 : décoder un JWT localement, sans le vérifier.

Usage :  python D03_decoder_jeton.py <jeton>
Montre qu'un JWT est lisible par n'importe qui : il est signé, pas chiffré.
Ne jamais coller un vrai jeton dans un décodeur en ligne.
"""
import base64
import json
import sys
from datetime import datetime, timezone


def decoder(partie):
    partie += "=" * (-len(partie) % 4)          # base64url sans remplissage
    return json.loads(base64.urlsafe_b64decode(partie))


jeton = sys.argv[1]
entete, contenu, signature = jeton.split(".")
print("EN-TÊTE  :", json.dumps(decoder(entete), ensure_ascii=False))
print("CONTENU  :", json.dumps(decoder(contenu), ensure_ascii=False, indent=2))
for champ in ("iat", "exp"):
    if champ in decoder(contenu):
        print(f"{champ:9}:", datetime.fromtimestamp(decoder(contenu)[champ], timezone.utc).isoformat())
print("SIGNATURE:", signature[:20] + "...  (illisible sans la clé, et c'est elle qui empêche la modification)")
