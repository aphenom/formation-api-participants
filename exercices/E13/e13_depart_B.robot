*** Settings ***
Documentation       La session et les keywords sont fournis par le fichier de ressources.
...                 Compléter les tests marqués A COMPLETER à partir de votre fiche E08.
Resource            ../../robot/resources/api_souscriptions.resource
Suite Setup         Ouvrir Une Session Authentifiee


*** Variables ***
${ABONNE_RESILIE}    3
${ABONNE_CREDIT_FAIBLE}    4
${OFFRE_INEXISTANTE}    999
${OFFRE_EXISTANTE}    2
${ABONNE_ACTIF}    1
${ABONNE_INEXISTANT}    999


*** Test Cases ***
CT01 Lister Les Souscriptions D'Un Abonne Existant
    ${reponse}    GET On Session    api    /v1/abonnes/1/souscriptions
    Status Should Be    200    ${reponse}
    Should Not Be Empty    ${reponse.json()}

CT02 Souscrire Une Offre Valide Debite Le Credit
    ${credit_avant}    Lire Le Credit    ${ABONNE_ACTIF}
    ${reponse}    Souscrire Un Forfait    ${ABONNE_ACTIF}    ${OFFRE_EXISTANTE}
    Status Should Be    201    ${reponse}
    ${credit_apres}    Lire Le Credit    ${ABONNE_ACTIF}
    Should Be True    ${credit_apres} == ${credit_avant}-1000
    # A COMPLETER : vérifier le statut 201, puis que le crédit a baissé de 1000

CT03 Souscrire Une Offre Inexistante Est Refuse
    ${reponse}    Souscrire Un Forfait    ${ABONNE_ACTIF}    ${OFFRE_INEXISTANTE}
    L'Erreur Doit Etre    ${reponse}    422    offre-inconnue

CT04 Souscrire Pour Un Abonne Inexistant Est Refuse
    ${reponse}    Souscrire Un Forfait    ${ABONNE_INEXISTANT}    ${OFFRE_EXISTANTE}
    L'Erreur Doit Etre    ${reponse}    404    abonne-introuvable

CT05 Un Abonne Resilie Ne Peut Pas Souscrire
    ${reponse}    Souscrire Un Forfait    ${ABONNE_RESILIE}    ${OFFRE_EXISTANTE}
    L'Erreur Doit Etre    ${reponse}    409    abonne-inactif
    No Operation

CT06 Un Credit Insuffisant Bloque La Souscription
    ${reponse}    Souscrire Un Forfait    ${ABONNE_CREDIT_FAIBLE}    ${OFFRE_EXISTANTE}
    L'Erreur Doit Etre    ${reponse}    409    credit-insuffisant

CT09 Un Appel Sans Jeton Est Refuse
    GET  ${BASE_URL}/v1/abonnes/${ABONNE_ACTIF}/souscriptions    expected_status=401

# A COMPLETER : CT07, CT08, CT10, CT11, CT12. Pour CT10 et CT11, ouvrir une seconde session
# avec Ouvrir Une Session Authentifiee    appli-lecture    secret-lecture    alias=lecture
