*** Settings ***
Documentation    Suites de tests de l'API Souscriptions. Les données sont réinitialisées une fois au départ.

Resource         ../resources/api_souscriptions.resource

Suite Setup      Reinitialiser Les Donnees
