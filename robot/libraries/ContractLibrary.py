"""Validation des réponses de l'API contre son contrat OpenAPI 3.1.

Usage dans une suite :
    Library    ../libraries/ContractLibrary.py    ${BASE_URL}/openapi.json
    La Reponse Respecte Le Contrat    ${reponse}    /v1/abonnes/{abonne_id}    get

Ce n'est pas du contract testing piloté par le consommateur : on vérifie que la réponse
réelle est conforme au schéma déclaré par le producteur.
"""
import requests
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012
from robot.api.deco import keyword, library


@library(scope="SUITE")
class ContractLibrary:
    def __init__(self, url_contrat):
        self.url_contrat = url_contrat
        self._contrat = None

    def _charger(self):
        if self._contrat is None:
            self._contrat = requests.get(self.url_contrat, timeout=5).json()
        return self._contrat

    @keyword("La Reponse Respecte Le Contrat")
    def la_reponse_respecte_le_contrat(self, reponse, chemin, methode, statut=None):
        """Échoue si le corps de ``reponse`` ne respecte pas le schéma déclaré pour ce chemin, cette méthode et ce statut."""
        contrat = self._charger()
        statut = str(statut or reponse.status_code)
        try:
            contenu = contrat["paths"][chemin][methode.lower()]["responses"][statut]["content"]
        except KeyError:
            raise AssertionError(f"Le contrat ne déclare pas de réponse {statut} pour {methode.upper()} {chemin}.")
        type_media = next(iter(contenu))
        pointeur = "/".join(["#", "paths", chemin.replace("~", "~0").replace("/", "~1"), methode.lower(),
                             "responses", statut, "content", type_media.replace("/", "~1"), "schema"])
        registre = Registry().with_resource("urn:contrat", Resource.from_contents(contrat, default_specification=DRAFT202012))
        validateur = Draft202012Validator({"$ref": "urn:contrat" + pointeur}, registry=registre)
        erreurs = sorted(validateur.iter_errors(reponse.json()), key=lambda e: list(e.path))
        if erreurs:
            details = "\n".join(f"- {'/'.join(map(str, e.path)) or '(racine)'} : {e.message}" for e in erreurs[:10])
            raise AssertionError(f"Réponse non conforme au contrat pour {methode.upper()} {chemin} ({statut}) :\n{details}")
