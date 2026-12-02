*** Settings ***
Documentation    Keywords partagés pour tester l'API Souscriptions.
...              Couche technique (session, jeton) et couche métier (souscrire, créer un abonné).

Library          Collections
Library          RequestsLibrary


*** Variables ***
${BASE_URL}         http://localhost:8000
${CLE_API}          cle-demo-001
# Les secrets sont lus dans les variables d'environnement, avec une valeur par défaut de formation.
${CLIENT_ID}        %{API_CLIENT_ID=appli-partenaire}
${CLIENT_SECRET}    %{API_CLIENT_SECRET=secret-partenaire}


*** Keywords ***
Obtenir Un Jeton
    [Documentation]    Couche technique. Demande un jeton OAuth2 client_credentials et le retourne.
    [Arguments]    ${client_id}=${CLIENT_ID}    ${client_secret}=${CLIENT_SECRET}
    VAR    &{formulaire}    grant_type=client_credentials
    ...    client_id=${client_id}    client_secret=${client_secret}
    ${reponse}    POST    ${BASE_URL}/v1/token    data=${formulaire}    expected_status=200
    RETURN    ${reponse.json()}[access_token]

Ouvrir Une Session Authentifiee
    [Documentation]    Couche technique. Crée une session HTTP avec un jeton valide dans l'en-tête Authorization.
    [Arguments]    ${client_id}=${CLIENT_ID}    ${client_secret}=${CLIENT_SECRET}    ${alias}=api
    ${jeton}    Obtenir Un Jeton    ${client_id}    ${client_secret}
    VAR    &{entetes}    Authorization=Bearer ${jeton}
    Create Session    ${alias}    ${BASE_URL}    headers=${entetes}    timeout=5

Ouvrir Une Session Catalogue
    [Documentation]    Couche technique. Session "catalogue" authentifiée par clé d'API, pour /v1/offres.
    VAR    &{entetes}    X-API-Key=${CLE_API}
    Create Session    catalogue    ${BASE_URL}    headers=${entetes}    timeout=5

Reinitialiser Les Donnees
    [Documentation]    Remet l'API dans son état initial. Appelé en préparation de suite.
    ${jeton}    Obtenir Un Jeton    appli-admin    secret-admin
    VAR    &{entetes}    Authorization=Bearer ${jeton}
    POST    ${BASE_URL}/v1/admin/reinitialiser    headers=${entetes}    expected_status=204

L'Erreur Doit Etre
    [Documentation]    Vérifie une réponse d'erreur au format Problem Details (RFC 9457).
    [Arguments]    ${reponse}    ${statut}    ${code}
    Status Should Be    ${statut}    ${reponse}
    Should Be Equal    ${reponse.headers}[content-type]    application/problem+json
    Should End With    ${reponse.json()}[type]    /${code}

Creer Un Abonne
    [Documentation]    Couche métier. Crée un abonné et retourne son identifiant.
    [Arguments]    ${msisdn}    ${nom}=Test    ${prenom}=Robot    ${credit}=${10000}
    VAR    &{corps}    msisdn=${msisdn}    nom=${nom}    prenom=${prenom}    credit=${credit}
    ${reponse}    POST On Session    api    /v1/abonnes    json=${corps}    expected_status=201
    RETURN    ${reponse.json()}[id]

Souscrire Un Forfait
    [Documentation]    Couche métier. Envoie la souscription et retourne la réponse, sans présumer du statut.
    [Arguments]    ${abonne_id}    ${offre_id}    ${session}=api
    VAR    &{corps}    offre_id=${offre_id}
    ${reponse}    POST On Session    ${session}    /v1/abonnes/${abonne_id}/souscriptions
    ...    json=${corps}    expected_status=anything
    RETURN    ${reponse}

Lire Le Credit
    [Documentation]    Couche métier. Retourne le crédit courant d'un abonné.
    [Arguments]    ${abonne_id}
    ${reponse}    GET On Session    api    /v1/abonnes/${abonne_id}
    RETURN    ${reponse.json()}[credit]
