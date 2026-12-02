*** Settings ***
Documentation       E09 : premier test. S'il passe, l'installation est complète.


*** Test Cases ***
Robot Framework Est Installe
    Log To Console    Bonjour depuis Robot Framework ${{robot.version.VERSION}}
    Should Be True    ${{int(robot.version.VERSION.split('.')[0])}} >= 7

RequestsLibrary Est Installee
    Import Library    RequestsLibrary
