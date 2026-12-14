*** Settings ***
Documentation       E12 Correction des tests de l'exercice 12
Library    forfaits.py


*** Test Cases ***
Normaliser Un Numero Avec Des Espaces
    [Template]    Numero Doit Devenir
    07 00 00 00 01    +2250700000001
    00225 0700000001    +2250700000001

Prix Sans Remise Est Prix Unitaire
    Prix Doit Devenir    1000    1    0    1000

Prix Avec Remise Est Arrondi
    [Template]    Prix Doit Devenir
    1500    3    10    4050
    1500    3    20    3600

Conversion Des Volumes En Mo
    [Template]    Volume Doit Avoir Mo
    1,5 Go    1536
    500 Mo    500


*** Keywords ***
Numero Doit Devenir
    [Documentation]   Vérifie que la normalisation d'un numéro de téléphone est correcte.
    [Arguments]    ${numero}    ${attendu}
    ${a}=    Normaliser Numero    ${numero}
    Should Be Equal    ${a}    ${attendu}

Prix Doit Devenir
    [Documentation]   Vérifie que le calcul du prix est correct.
    [Arguments]    ${prix}    ${quantite}    ${remise}    ${attendu}
    ${a}=    Calculer Prix    ${prix}    ${quantite}    ${remise}
    Should Be Equal As Integers    ${a}    ${attendu}

Volume Doit Avoir Mo
    [Documentation]   Vérifie que la conversion du volume en Mo est correcte.
    [Arguments]    ${volume}    ${attendu}
    ${a}=    Convertir Volume En Mo    ${volume}
    Should Be Equal As Integers    ${a}    ${attendu}