*** Settings ***
Library    forfaits.py
*** Test Cases ***
test1
    ${a}=    Normaliser Numero    07 00 00 00 01
    Should Be Equal    ${a}    +2250700000001
    ${b}=    Normaliser Numero    00225 0700000001
    Should Be Equal    ${b}    +2250700000001
    ${c}=    Calculer Prix    1000    1    0
    Should Be Equal As Integers    ${c}    1000
    Sleep    2s
test2
    ${x}=    Calculer Prix    1500    3    10
    Should Be True    ${x}==4050
    ${x}=    Calculer Prix    1500    3    20
    Should Be True    ${x}==3600
test 3 volumes
    ${v}=    Convertir Volume En Mo    1,5 Go
    Should Be True    ${v}==1536
    ${v}=    Convertir Volume En Mo    500 Mo
    Should Be True    ${v}==500
