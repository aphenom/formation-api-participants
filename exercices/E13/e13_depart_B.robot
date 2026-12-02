*** Settings ***
Documentation       E13, variante B : point de départ. La session et les keywords sont fournis par le fichier de ressources.
...                 Compléter les tests marqués A COMPLETER à partir de votre fiche E08.
Resource            ../../robot/resources/api_souscriptions.resource
Suite Setup         Ouvrir Une Session Authentifiee


*** Test Cases ***
CT01 Lister Les Souscriptions D'Un Abonne Existant
    ${reponse}    GET On Session    api    /v1/abonnes/1/souscriptions
    Status Should Be    200    ${reponse}
    Should Not Be Empty    ${reponse.json()}

CT02 Souscrire Une Offre Valide Debite Le Credit
    ${credit_avant}    Lire Le Credit    1
    ${reponse}    Souscrire Un Forfait    1    2
    # A COMPLETER : vérifier le statut 201, puis que le crédit a baissé de 1000

CT03 Souscrire Une Offre Inexistante Est Refuse
    ${reponse}    Souscrire Un Forfait    1    999
    L'Erreur Doit Etre    ${reponse}    422    offre-inconnue

CT04 Souscrire Pour Un Abonne Inexistant Est Refuse
    # A COMPLETER
    No Operation

CT05 Un Abonne Resilie Ne Peut Pas Souscrire
    # A COMPLETER : l'abonné 3 est résilié
    No Operation

CT06 Un Credit Insuffisant Bloque La Souscription
    # A COMPLETER : l'abonné 4 n'a que 150 FCFA
    No Operation

CT09 Un Appel Sans Jeton Est Refuse
    # Astuce : utiliser GET sans session, avec expected_status=anything
    # A COMPLETER
    No Operation

# A COMPLETER : CT07, CT08, CT10, CT11, CT12. Pour CT10 et CT11, ouvrir une seconde session
# avec Ouvrir Une Session Authentifiee    appli-lecture    secret-lecture    alias=lecture
