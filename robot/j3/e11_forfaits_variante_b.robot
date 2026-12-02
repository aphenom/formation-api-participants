*** Settings ***
Documentation       E11, variante B : compléter les 6 tests. Les lignes à écrire sont signalées par A COMPLETER.
Library             forfaits.py


*** Test Cases ***
Un Numero Avec Espaces Est Normalise
    ${obtenu}=    Normaliser Numero    07 00 00 00 01
    Should Be Equal    ${obtenu}    +2250700000001

Un Numero Avec Prefixe 00225 Est Normalise
    ${obtenu}=    Normaliser Numero    00225 0700000001
    # A COMPLETER : vérifier le résultat

Un Numero Trop Court Est Refuse
    # A COMPLETER : utiliser Run Keyword And Expect Error avec le motif ValueError*
    No Operation

Le Prix Avec Remise Est Arrondi
    # A COMPLETER : 3 pass à 1500 FCFA avec 10 % de remise doivent coûter 4050 FCFA
    No Operation

Les Volumes En Go Sont Convertis En Mo
    ${obtenu}=    Convertir Volume En Mo    1,5 Go
    # A COMPLETER : 1,5 Go vaut 1536 Mo

Les Volumes En Mo Restent Inchanges
    # A COMPLETER
    No Operation
