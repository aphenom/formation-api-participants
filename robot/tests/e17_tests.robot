*** Settings ***
Documentation       E17 Correction du cas pratique : API avec l'implémentation de référence des transferts.
Resource            ../resources/api_souscriptions.resource
Library             ../libraries/ContractLibrary.py    ${BASE_URL}/openapi.json

Suite Setup         Run Keywords    Ouvrir Une Session Authentifiee    AND    Reinitialiser Les Donnees

Test Template    Un Transfert Doit Etre Echoue


*** Test Cases ***    id_source    id_dest    montant    statut    code
Montant Inférieur Au Seuil Minimum    1   +2250700000002   99    422    donnees-invalides
Montant Supérieur Au Seuil Maximum    3   +2250700000001   5001    409    abonne-inactif
Abonne Inexistant    99   +2250700000001   5000    404    abonne-introuvable

#*** Test Cases ***    msisdn_source    msisdn_dest    montant    statut    code
#Montant Inférieur Au Seuil Minimum    +2250707070703    +2250707070704    99    422    donnees-invalides
#Montant Supérieur Au Seuil Maximum    +2250707070705    +2250707070706    5001    422    donnees-invalides

#T01 Respet Des Test Metier
#    [Template]     Un Transfert Doit Etre Echoue
#    +2250707070703    +2250707070704    99    422    donnees-invalides
#    +2250707070705    +2250707070706    5001    422    donnees-invalides



*** Keywords ***
Un Transfert Doit Etre Echoue
    [Documentation]    Vérifie qu'un transfert échoue avec le code d'erreur attendu.
    [Arguments]    ${id_source}    ${id_dest}    ${montant}    ${statut}    ${code}
    
    VAR    &{corps}    destinataire_msisdn=${id_dest}    montant=${montant}

    ${reponse}          POST On Session    api
    ...                  /v1/abonnes/${id_source}/transferts
    ...                  json=${corps}
    ...                  expected_status=anything
    L'Erreur Doit Etre   ${reponse}    ${statut}    ${code}
