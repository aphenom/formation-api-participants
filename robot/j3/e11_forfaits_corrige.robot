*** Settings ***
Documentation       E11, variante B : compléter les 6 tests. Les lignes à écrire sont signalées par A COMPLETER.
Library             forfaits.py


*** Test Cases ***
Un Numero Avec Espaces Est Normalise
    Numero Doit Devenir    07 00 00 00 01    +2250700000001

Un Numero Avec Prefixe 00225 Est Normalise
    Numero Doit Devenir    00225 0700000001    +2250700000001


*** Keywords ***

Numero Doit Devenir
    [Arguments]    ${numero}    ${attendu}
    ${obtenu}=    Normaliser Numero    ${numero}
    Should Be Equal    ${obtenu}    ${attendu}