*** Settings ***
Documentation       Test de contrat

Resource            ../resources/api_souscriptions.resource
Library             ../libraries/ContractLibrary.py    ${BASE_URL}/openapi.json

Suite Setup       Run Keywords    Ouvrir Une Session Authentifiee    AND    Ouvrir Une Session Catalogue


*** Test Cases ***

Contrat Du Catalogue
    [Tags]    smoke
    ${reponse}    GET On Session    catalogue    /v1/offres
    La Reponse Respecte Le Contrat    ${reponse}    /v1/offres    get

Contrat D'Un Abonne
    [Tags]    smoke
    ${reponse}    GET On Session    api    /v1/abonnes/1
    La Reponse Respecte Le Contrat    ${reponse}    /v1/abonnes/{abonne_id}    get

Contrat De La liste Des Abonnes
    ${reponse}    GET On Session    api    /v1/abonnes
    La Reponse Respecte Le Contrat    ${reponse}    /v1/abonnes    get

Contrat De Souscriptions D'Un Abonne
    ${reponse}    Souscrire Un Forfait    1    2
    La Reponse Respecte Le Contrat    ${reponse}    /v1/abonnes/{abonne_id}/souscriptions    post

Contrat D'Un Abonne Inexistant
    ${reponse}    GET On Session    api    /v1/abonnes/999        expected_status=404
    La Reponse Respecte Le Contrat    ${reponse}    /v1/abonnes/{abonne_id}    get    statut=404
