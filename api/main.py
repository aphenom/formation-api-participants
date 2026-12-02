"""API Souscriptions, API fictive de la formation Développement API et Robot Framework.

Lancement :  python -m uvicorn main:app --port 8000   (depuis le dossier api)
Documentation interactive : http://localhost:8000/docs

Variables d'environnement facultatives :
  ACTIVER_TRANSFERTS=1   active l'implémentation de référence des transferts (cas final E17)
  MODE_CONTRAT_CASSE=1   renomme le champ msisdn en numero dans les réponses (démonstration D06)
  LIMITE_PAR_MINUTE=20   plafond de requêtes par clé d'API sur /v1/offres
  DUREE_JETON=3600       durée de vie d'un jeton en secondes
"""
import base64
import copy
import os
import time
from datetime import date, datetime, timedelta, timezone
from typing import Literal, Optional

import jwt
from fastapi import Depends, FastAPI, Form, Query, Request, Security
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.models import OAuthFlowClientCredentials, OAuthFlows
from fastapi.responses import JSONResponse, Response
from fastapi.security import APIKeyHeader, OAuth2
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

# ---------------------------------------------------------------- configuration
SECRET_JWT = os.getenv("SECRET_JWT", "secret-de-formation-a-ne-jamais-utiliser-en-production")
DUREE_JETON = int(os.getenv("DUREE_JETON", "3600"))
LIMITE_PAR_MINUTE = int(os.getenv("LIMITE_PAR_MINUTE", "20"))
ACTIVER_TRANSFERTS = os.getenv("ACTIVER_TRANSFERTS") == "1"
MODE_CONTRAT_CASSE = os.getenv("MODE_CONTRAT_CASSE") == "1"
PLAFOND_TRANSFERT = 5000
PLAFOND_JOURNALIER = 20000

TOUTES_PORTEES = {
    "offres:read": "Lire le catalogue",
    "abonnes:read": "Lire les abonnés",
    "abonnes:write": "Créer et modifier les abonnés",
    "souscriptions:read": "Lire les souscriptions",
    "souscriptions:write": "Souscrire un forfait",
    "transferts:read": "Lire les transferts",
    "transferts:write": "Transférer du crédit",
    "admin": "Réinitialiser les données de formation",
}

# Clients OAuth2 de formation. Les secrets sont volontairement simples.
CLIENTS = {
    "appli-partenaire": {"secret": "secret-partenaire", "portees": [p for p in TOUTES_PORTEES if p != "admin"]},
    "appli-lecture": {"secret": "secret-lecture", "portees": ["abonnes:read", "souscriptions:read", "transferts:read"]},
    "appli-abonne-1": {"secret": "secret-abonne-1", "portees": ["souscriptions:read", "souscriptions:write"], "abonne_id": 1},
    "appli-expiration": {"secret": "secret-expiration", "portees": ["abonnes:read", "souscriptions:read"], "duree": 5},
    "appli-admin": {"secret": "secret-admin", "portees": ["admin"]},
}
CLES_API = {"cle-demo-001": "Catalogue public", "cle-demo-002": "Seconde clé de démonstration"}

# ---------------------------------------------------------------- données
OFFRES_INITIALES = [
    {"id": 1, "nom": "Pass Jour 500 Mo", "type": "data", "prix": 200, "volume_mo": 500, "minutes": 0, "validite_jours": 1},
    {"id": 2, "nom": "Pass Semaine 2 Go", "type": "data", "prix": 1000, "volume_mo": 2048, "minutes": 0, "validite_jours": 7},
    {"id": 3, "nom": "Pass Mois 10 Go", "type": "data", "prix": 5000, "volume_mo": 10240, "minutes": 0, "validite_jours": 30},
    {"id": 4, "nom": "Pass Mois 25 Go", "type": "data", "prix": 10000, "volume_mo": 25600, "minutes": 0, "validite_jours": 30},
    {"id": 5, "nom": "Appels Jour 30 min", "type": "voix", "prix": 300, "volume_mo": 0, "minutes": 30, "validite_jours": 1},
    {"id": 6, "nom": "Appels Semaine 120 min", "type": "voix", "prix": 1500, "volume_mo": 0, "minutes": 120, "validite_jours": 7},
    {"id": 7, "nom": "Appels Mois 500 min", "type": "voix", "prix": 5000, "volume_mo": 0, "minutes": 500, "validite_jours": 30},
    {"id": 8, "nom": "Mixte Jour", "type": "mixte", "prix": 500, "volume_mo": 300, "minutes": 20, "validite_jours": 1},
    {"id": 9, "nom": "Mixte Semaine", "type": "mixte", "prix": 2500, "volume_mo": 3072, "minutes": 60, "validite_jours": 7},
    {"id": 10, "nom": "Mixte Mois", "type": "mixte", "prix": 8000, "volume_mo": 12288, "minutes": 300, "validite_jours": 30},
    {"id": 11, "nom": "Pass Nuit 5 Go", "type": "data", "prix": 500, "volume_mo": 5120, "minutes": 0, "validite_jours": 1},
    {"id": 12, "nom": "Mixte Mois Premium", "type": "mixte", "prix": 15000, "volume_mo": 40960, "minutes": 1000, "validite_jours": 30},
]
ABONNES_INITIAUX = [
    {"id": 1, "msisdn": "+2250700000001", "nom": "Kouassi", "prenom": "Awa", "statut": "actif", "credit": 12000},
    {"id": 2, "msisdn": "+2250700000002", "nom": "Traoré", "prenom": "Moussa", "statut": "actif", "credit": 3000},
    {"id": 3, "msisdn": "+2250700000003", "nom": "Yao", "prenom": "Ange", "statut": "resilie", "credit": 5000},
    {"id": 4, "msisdn": "+2250700000004", "nom": "Koné", "prenom": "Fatou", "statut": "actif", "credit": 150},
    {"id": 5, "msisdn": "+2250700000005", "nom": "Bamba", "prenom": "Ibrahim", "statut": "actif", "credit": 50000},
]
ETAT = {}


def reinitialiser():
    ETAT["offres"] = copy.deepcopy(OFFRES_INITIALES)
    ETAT["abonnes"] = {a["id"]: {**a, "date_creation": "2026-01-15"} for a in copy.deepcopy(ABONNES_INITIAUX)}
    ETAT["souscriptions"] = {1: {"id": 1, "abonne_id": 1, "offre_id": 2, "date_souscription": "2026-10-01",
                                 "date_expiration": "2026-10-08", "statut": "active", "prix_paye": 1000}}
    ETAT["transferts"] = {}
    ETAT["compteurs"] = {"abonne": 6, "souscription": 2, "transfert": 1}
    ETAT["debit"] = {}


reinitialiser()

# ---------------------------------------------------------------- modèles
class Probleme(BaseModel):
    type: str = Field(description="URI identifiant le type d'erreur")
    title: str
    status: int
    detail: str
    instance: str


class Offre(BaseModel):
    id: int
    nom: str
    type: Literal["data", "voix", "mixte"]
    prix: int = Field(description="Prix TTC en FCFA")
    volume_mo: int
    minutes: int
    validite_jours: int


class PageOffres(BaseModel):
    elements: list[Offre]
    total: int
    offset: int
    limit: int


class Abonne(BaseModel):
    id: int
    msisdn: str = Field(examples=["+2250700000001"])
    nom: str
    prenom: str
    statut: Literal["actif", "suspendu", "resilie"]
    credit: int = Field(description="Crédit disponible en FCFA")
    date_creation: str


class PageAbonnes(BaseModel):
    elements: list[Abonne]
    total: int
    offset: int
    limit: int


MSISDN = r"^\+225\d{10}$"


class AbonneCreation(BaseModel):
    msisdn: str = Field(pattern=MSISDN, examples=["+2250700000099"])
    nom: str = Field(min_length=1, max_length=50)
    prenom: str = Field(min_length=1, max_length=50)
    credit: int = Field(default=0, ge=0)


class AbonneRemplacement(BaseModel):
    msisdn: str = Field(pattern=MSISDN)
    nom: str = Field(min_length=1, max_length=50)
    prenom: str = Field(min_length=1, max_length=50)


class AbonneModification(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=1, max_length=50)
    prenom: Optional[str] = Field(default=None, min_length=1, max_length=50)
    statut: Optional[Literal["actif", "suspendu", "resilie"]] = None


class Souscription(BaseModel):
    id: int
    abonne_id: int
    offre_id: int
    date_souscription: str
    date_expiration: str
    statut: Literal["active", "expiree"]
    prix_paye: int


class SouscriptionCreation(BaseModel):
    offre_id: int = Field(examples=[2])


class Transfert(BaseModel):
    id: int
    emetteur_id: int
    destinataire_msisdn: str
    montant: int
    date_transfert: str


class TransfertCreation(BaseModel):
    destinataire_msisdn: str = Field(pattern=MSISDN)
    montant: int = Field(ge=100, description="Montant en FCFA, minimum 100")


class Jeton(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    scope: str


# ---------------------------------------------------------------- erreurs
class ProblemeAPI(Exception):
    def __init__(self, status, code, titre, detail, entetes=None):
        self.status, self.code, self.titre, self.detail, self.entetes = status, code, titre, detail, entetes or {}


def probleme(request, status, code, titre, detail, entetes=None, extra=None):
    corps = {"type": f"https://api-souscriptions.example/erreurs/{code}", "title": titre,
             "status": status, "detail": detail, "instance": request.url.path}
    if extra:
        corps.update(extra)
    return JSONResponse(corps, status_code=status, media_type="application/problem+json", headers=entetes)


ERREURS = {
    401: {"model": Probleme, "description": "Authentification absente ou invalide"},
    403: {"model": Probleme, "description": "Portée insuffisante"},
    404: {"model": Probleme, "description": "Ressource introuvable"},
    422: {"model": Probleme, "description": "Données invalides"},
}

app = FastAPI(
    title="API Souscriptions (fictive)",
    version="1.0.0",
    description="API de formation. Données fictives, aucun lien avec un système réel d'opérateur.",
    servers=[{"url": "http://localhost:8000", "description": "Poste local"}],
    openapi_tags=[{"name": "Authentification"}, {"name": "Offres"}, {"name": "Abonnés"},
                  {"name": "Souscriptions"}, {"name": "Transferts"}, {"name": "Administration"}],
)


@app.exception_handler(ProblemeAPI)
async def _gerer_probleme(request: Request, exc: ProblemeAPI):
    return probleme(request, exc.status, exc.code, exc.titre, exc.detail, exc.entetes)


@app.exception_handler(RequestValidationError)
async def _gerer_validation(request: Request, exc: RequestValidationError):
    erreurs = [{"champ": ".".join(str(x) for x in e["loc"][1:]) or e["loc"][0], "message": e["msg"]} for e in exc.errors()]
    return probleme(request, 422, "donnees-invalides", "Données invalides",
                    "Un ou plusieurs champs ne respectent pas le contrat.", extra={"erreurs": erreurs})


@app.exception_handler(StarletteHTTPException)
async def _gerer_http(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return probleme(request, 404, "route-inconnue", "Route inconnue", f"Aucun endpoint ne correspond à {request.url.path}.")
    return probleme(request, exc.status_code, "erreur-http", "Erreur HTTP", str(exc.detail))


# ---------------------------------------------------------------- sécurité
schema_oauth2 = OAuth2(flows=OAuthFlows(clientCredentials=OAuthFlowClientCredentials(tokenUrl="/v1/token", scopes=TOUTES_PORTEES)),
                       auto_error=False, scheme_name="OAuth2ClientCredentials")
schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False, scheme_name="CleAPI")
FENETRES = {}


def exiger_cle(request: Request, cle: Optional[str] = Security(schema_cle)):
    if "api_key" in request.query_params or "cle" in request.query_params:
        raise ProblemeAPI(401, "cle-dans-url", "Clé d'API mal placée",
                          "La clé d'API doit être transmise dans l'en-tête X-API-Key, jamais dans l'URL.")
    if not cle or cle not in CLES_API:
        raise ProblemeAPI(401, "cle-invalide", "Clé d'API absente ou invalide", "En-tête X-API-Key absent ou inconnu.")
    maintenant = time.time()
    debut, nombre = FENETRES.get(cle, (maintenant, 0))
    if maintenant - debut >= 60:
        debut, nombre = maintenant, 0
    nombre += 1
    FENETRES[cle] = (debut, nombre)
    if nombre > LIMITE_PAR_MINUTE:
        attente = max(1, int(60 - (maintenant - debut)))
        raise ProblemeAPI(429, "limite-de-debit", "Trop de requêtes",
                          f"Plafond de {LIMITE_PAR_MINUTE} requêtes par minute atteint.", {"Retry-After": str(attente)})
    return cle


def jeton_courant(autorisation: Optional[str] = Security(schema_oauth2)):
    entete = {"WWW-Authenticate": "Bearer"}
    if not autorisation or not autorisation.lower().startswith("bearer "):
        raise ProblemeAPI(401, "jeton-absent", "Authentification requise", "En-tête Authorization: Bearer absent.", entete)
    try:
        return jwt.decode(autorisation[7:], SECRET_JWT, algorithms=["HS256"], audience="api-souscriptions")
    except jwt.ExpiredSignatureError:
        raise ProblemeAPI(401, "jeton-expire", "Jeton expiré", "Le jeton a expiré, demandez-en un nouveau.", entete)
    except jwt.PyJWTError:
        raise ProblemeAPI(401, "jeton-invalide", "Jeton invalide", "Signature ou format du jeton invalide.", entete)


def portee(nom):
    def verifier(jeton: dict = Depends(jeton_courant)):
        if nom not in jeton.get("scope", "").split():
            raise ProblemeAPI(403, "portee-insuffisante", "Portée insuffisante", f"Ce jeton n'a pas la portée {nom}.")
        return jeton
    return verifier


def controler_appartenance(jeton, abonne_id):
    # Un client lié à un abonné ne voit que cet abonné. On répond 404 pour ne pas révéler l'existence de l'autre.
    if "abonne_id" in jeton and jeton["abonne_id"] != abonne_id:
        raise ProblemeAPI(404, "abonne-introuvable", "Abonné introuvable", f"Aucun abonné {abonne_id}.")


# ---------------------------------------------------------------- utilitaires
def abonne_ou_404(abonne_id):
    a = ETAT["abonnes"].get(abonne_id)
    if not a:
        raise ProblemeAPI(404, "abonne-introuvable", "Abonné introuvable", f"Aucun abonné {abonne_id}.")
    return a


def exposer(a):
    a = dict(a)
    if MODE_CONTRAT_CASSE:
        a["numero"] = a.pop("msisdn")
    return a


def page(liste, offset, limit):
    return {"elements": liste[offset:offset + limit], "total": len(liste), "offset": offset, "limit": limit}


# ---------------------------------------------------------------- endpoints
@app.post("/v1/token", response_model=Jeton, tags=["Authentification"],
          summary="Obtenir un jeton (OAuth2 client_credentials)",
          responses={400: {"description": "Requête de jeton invalide (format RFC 6749)"}, 401: {"description": "Client inconnu (format RFC 6749)"}})
def obtenir_jeton(request: Request, grant_type: str = Form(...), client_id: Optional[str] = Form(None),
                  client_secret: Optional[str] = Form(None), scope: Optional[str] = Form(None)):
    entete = request.headers.get("authorization", "")
    if entete.lower().startswith("basic "):
        try:
            client_id, client_secret = base64.b64decode(entete[6:]).decode().split(":", 1)
        except Exception:
            return JSONResponse({"error": "invalid_client"}, status_code=401)
    if grant_type != "client_credentials":
        return JSONResponse({"error": "unsupported_grant_type"}, status_code=400)
    client = CLIENTS.get(client_id or "")
    if not client or client["secret"] != client_secret:
        return JSONResponse({"error": "invalid_client"}, status_code=401, headers={"WWW-Authenticate": "Basic"})
    portees = client["portees"]
    if scope:
        demandees = scope.split()
        if any(p not in portees for p in demandees):
            return JSONResponse({"error": "invalid_scope"}, status_code=400)
        portees = demandees
    duree = client.get("duree", DUREE_JETON)
    maintenant = datetime.now(timezone.utc)
    contenu = {"sub": client_id, "aud": "api-souscriptions", "iat": maintenant,
               "exp": maintenant + timedelta(seconds=duree), "scope": " ".join(portees)}
    if "abonne_id" in client:
        contenu["abonne_id"] = client["abonne_id"]
    return {"access_token": jwt.encode(contenu, SECRET_JWT, algorithm="HS256"),
            "token_type": "Bearer", "expires_in": duree, "scope": " ".join(portees)}


@app.get("/v1/offres", response_model=PageOffres, tags=["Offres"], summary="Lister le catalogue",
         responses={401: ERREURS[401], 422: ERREURS[422], 429: {"model": Probleme, "description": "Limite de débit atteinte"}})
def lister_offres(type: Optional[Literal["data", "voix", "mixte"]] = Query(None, description="Filtre par type"),
                  offset: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=50), _=Depends(exiger_cle)):
    offres = [o for o in ETAT["offres"] if type is None or o["type"] == type]
    return page(offres, offset, limit)


@app.get("/v1/offres/{offre_id}", response_model=Offre, tags=["Offres"], summary="Consulter une offre",
         responses={401: ERREURS[401], 404: ERREURS[404], 429: {"model": Probleme, "description": "Limite de débit atteinte"}})
def lire_offre(offre_id: int, _=Depends(exiger_cle)):
    for o in ETAT["offres"]:
        if o["id"] == offre_id:
            return o
    raise ProblemeAPI(404, "offre-introuvable", "Offre introuvable", f"Aucune offre {offre_id}.")


@app.get("/v1/abonnes", response_model=PageAbonnes, tags=["Abonnés"], summary="Lister les abonnés",
         responses={401: ERREURS[401], 403: ERREURS[403], 422: ERREURS[422]})
def lister_abonnes(statut: Optional[Literal["actif", "suspendu", "resilie"]] = None,
                   offset: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=50), jeton=Depends(portee("abonnes:read"))):
    liste = [exposer(a) for a in ETAT["abonnes"].values() if statut is None or a["statut"] == statut]
    if "abonne_id" in jeton:
        liste = [a for a in liste if a["id"] == jeton["abonne_id"]]
    return JSONResponse(page(liste, offset, limit))


@app.post("/v1/abonnes", response_model=Abonne, status_code=201, tags=["Abonnés"], summary="Créer un abonné",
          responses={401: ERREURS[401], 403: ERREURS[403], 409: {"model": Probleme, "description": "Numéro déjà attribué"}, 422: ERREURS[422]})
def creer_abonne(corps: AbonneCreation, _=Depends(portee("abonnes:write"))):
    if any(a["msisdn"] == corps.msisdn for a in ETAT["abonnes"].values()):
        raise ProblemeAPI(409, "msisdn-existant", "Numéro déjà attribué", f"Le numéro {corps.msisdn} existe déjà.")
    nouvel_id = ETAT["compteurs"]["abonne"]
    ETAT["compteurs"]["abonne"] += 1
    a = {"id": nouvel_id, **corps.model_dump(), "statut": "actif", "date_creation": date.today().isoformat()}
    ETAT["abonnes"][nouvel_id] = a
    return JSONResponse(exposer(a), status_code=201, headers={"Location": f"/v1/abonnes/{nouvel_id}"})


@app.get("/v1/abonnes/{abonne_id}", response_model=Abonne, tags=["Abonnés"], summary="Consulter un abonné",
         responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404]})
def lire_abonne(abonne_id: int, jeton=Depends(portee("abonnes:read"))):
    controler_appartenance(jeton, abonne_id)
    return JSONResponse(exposer(abonne_ou_404(abonne_id)))


@app.put("/v1/abonnes/{abonne_id}", response_model=Abonne, tags=["Abonnés"], summary="Remplacer un abonné",
         responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404], 422: ERREURS[422]})
def remplacer_abonne(abonne_id: int, corps: AbonneRemplacement, _=Depends(portee("abonnes:write"))):
    a = abonne_ou_404(abonne_id)
    a.update(corps.model_dump())
    return JSONResponse(exposer(a))


@app.patch("/v1/abonnes/{abonne_id}", response_model=Abonne, tags=["Abonnés"], summary="Modifier partiellement un abonné",
           responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404], 422: ERREURS[422]})
def modifier_abonne(abonne_id: int, corps: AbonneModification, _=Depends(portee("abonnes:write"))):
    a = abonne_ou_404(abonne_id)
    a.update(corps.model_dump(exclude_none=True))
    return JSONResponse(exposer(a))


@app.delete("/v1/abonnes/{abonne_id}", status_code=204, tags=["Abonnés"], summary="Supprimer un abonné",
            responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404]})
def supprimer_abonne(abonne_id: int, _=Depends(portee("abonnes:write"))):
    abonne_ou_404(abonne_id)
    del ETAT["abonnes"][abonne_id]
    return Response(status_code=204)


@app.get("/v1/abonnes/{abonne_id}/souscriptions", response_model=list[Souscription], tags=["Souscriptions"],
         summary="Lister les souscriptions d'un abonné", responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404]})
def lister_souscriptions(abonne_id: int, jeton=Depends(portee("souscriptions:read"))):
    controler_appartenance(jeton, abonne_id)
    abonne_ou_404(abonne_id)
    return [s for s in ETAT["souscriptions"].values() if s["abonne_id"] == abonne_id]


@app.post("/v1/abonnes/{abonne_id}/souscriptions", response_model=Souscription, status_code=201, tags=["Souscriptions"],
          summary="Souscrire un forfait",
          responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404],
                     409: {"model": Probleme, "description": "Abonné résilié ou crédit insuffisant"}, 422: ERREURS[422]})
def souscrire(abonne_id: int, corps: SouscriptionCreation, jeton=Depends(portee("souscriptions:write"))):
    controler_appartenance(jeton, abonne_id)
    a = abonne_ou_404(abonne_id)
    offre = next((o for o in ETAT["offres"] if o["id"] == corps.offre_id), None)
    if not offre:
        raise ProblemeAPI(422, "offre-inconnue", "Offre inconnue", f"L'offre {corps.offre_id} n'existe pas.")
    if a["statut"] != "actif":
        raise ProblemeAPI(409, "abonne-inactif", "Abonné inactif", f"L'abonné {abonne_id} est {a['statut']}.")
    if a["credit"] < offre["prix"]:
        raise ProblemeAPI(409, "credit-insuffisant", "Crédit insuffisant",
                          f"Crédit de {a['credit']} FCFA pour une offre à {offre['prix']} FCFA.")
    a["credit"] -= offre["prix"]
    sid = ETAT["compteurs"]["souscription"]
    ETAT["compteurs"]["souscription"] += 1
    aujourd_hui = date.today()
    s = {"id": sid, "abonne_id": abonne_id, "offre_id": offre["id"], "date_souscription": aujourd_hui.isoformat(),
         "date_expiration": (aujourd_hui + timedelta(days=offre["validite_jours"])).isoformat(),
         "statut": "active", "prix_paye": offre["prix"]}
    ETAT["souscriptions"][sid] = s
    return JSONResponse(s, status_code=201, headers={"Location": f"/v1/abonnes/{abonne_id}/souscriptions/{sid}"})


def exiger_transferts():
    if not ACTIVER_TRANSFERTS:
        raise ProblemeAPI(404, "route-inconnue", "Route inconnue", "Les transferts ne sont pas activés sur cette instance.")


@app.get("/v1/abonnes/{abonne_id}/transferts", response_model=list[Transfert], tags=["Transferts"],
         summary="Lister les transferts émis (implémentation de référence)",
         responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404]}, include_in_schema=ACTIVER_TRANSFERTS)
def lister_transferts(abonne_id: int, jeton=Depends(portee("transferts:read"))):
    exiger_transferts()
    controler_appartenance(jeton, abonne_id)
    abonne_ou_404(abonne_id)
    return [t for t in ETAT["transferts"].values() if t["emetteur_id"] == abonne_id]


@app.post("/v1/abonnes/{abonne_id}/transferts", response_model=Transfert, status_code=201, tags=["Transferts"],
          summary="Transférer du crédit (implémentation de référence)",
          responses={401: ERREURS[401], 403: ERREURS[403], 404: ERREURS[404],
                     409: {"model": Probleme, "description": "Crédit insuffisant ou plafond atteint"}, 422: ERREURS[422]},
          include_in_schema=ACTIVER_TRANSFERTS)
def transferer(abonne_id: int, corps: TransfertCreation, jeton=Depends(portee("transferts:write"))):
    exiger_transferts()
    controler_appartenance(jeton, abonne_id)
    emetteur = abonne_ou_404(abonne_id)
    dest = next((a for a in ETAT["abonnes"].values() if a["msisdn"] == corps.destinataire_msisdn), None)
    if not dest:
        raise ProblemeAPI(422, "destinataire-inconnu", "Destinataire inconnu", f"Aucun abonné {corps.destinataire_msisdn}.")
    if dest["id"] == abonne_id:
        raise ProblemeAPI(422, "transfert-vers-soi", "Transfert vers soi-même", "L'émetteur et le destinataire sont identiques.")
    if emetteur["statut"] != "actif" or dest["statut"] != "actif":
        raise ProblemeAPI(409, "abonne-inactif", "Abonné inactif", "L'émetteur et le destinataire doivent être actifs.")
    if corps.montant > PLAFOND_TRANSFERT:
        raise ProblemeAPI(409, "plafond-transfert", "Plafond par transfert dépassé", f"Maximum {PLAFOND_TRANSFERT} FCFA par transfert.")
    cle_jour = (abonne_id, date.today().isoformat())
    if ETAT["debit"].get(cle_jour, 0) + corps.montant > PLAFOND_JOURNALIER:
        raise ProblemeAPI(409, "plafond-journalier", "Plafond journalier atteint", f"Maximum {PLAFOND_JOURNALIER} FCFA par jour.")
    if emetteur["credit"] < corps.montant:
        raise ProblemeAPI(409, "credit-insuffisant", "Crédit insuffisant", f"Crédit de {emetteur['credit']} FCFA.")
    emetteur["credit"] -= corps.montant
    dest["credit"] += corps.montant
    ETAT["debit"][cle_jour] = ETAT["debit"].get(cle_jour, 0) + corps.montant
    tid = ETAT["compteurs"]["transfert"]
    ETAT["compteurs"]["transfert"] += 1
    t = {"id": tid, "emetteur_id": abonne_id, "destinataire_msisdn": corps.destinataire_msisdn,
         "montant": corps.montant, "date_transfert": date.today().isoformat()}
    ETAT["transferts"][tid] = t
    return JSONResponse(t, status_code=201, headers={"Location": f"/v1/abonnes/{abonne_id}/transferts/{tid}"})


@app.post("/v1/admin/reinitialiser", status_code=204, tags=["Administration"],
          summary="Remettre les données de formation à leur état initial", responses={401: ERREURS[401], 403: ERREURS[403]})
def reinitialiser_donnees(_=Depends(portee("admin"))):
    reinitialiser()
    FENETRES.clear()
    return Response(status_code=204)
