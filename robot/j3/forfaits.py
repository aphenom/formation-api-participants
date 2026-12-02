"""Librairie métier du jour 3. Chaque fonction devient un keyword Robot Framework :
normaliser_numero devient Normaliser Numero, et ainsi de suite."""
import re


def normaliser_numero(numero):
    """Transforme un numéro ivoirien saisi librement en format international +225XXXXXXXXXX.

    Accepte '07 00 00 00 01', '0700000001', '+225 07 00 00 00 01', '00225 0700000001'.
    Lève ValueError si le numéro ne compte pas 10 chiffres nationaux.
    """
    chiffres = re.sub(r"[\s.\-]", "", str(numero))
    if chiffres.startswith("+225"):
        chiffres = chiffres[4:]
    elif chiffres.startswith("00225"):
        chiffres = chiffres[5:]
    if not re.fullmatch(r"\d{10}", chiffres):
        raise ValueError(f"Numéro invalide : {numero}")
    return "+225" + chiffres


def calculer_prix(prix_unitaire, quantite=1, remise_pct=0):
    """Prix total en FCFA, remise en pourcentage, arrondi à l'unité. La remise ne peut dépasser 50 %."""
    prix_unitaire, quantite, remise_pct = int(prix_unitaire), int(quantite), float(remise_pct)
    if quantite < 1:
        raise ValueError("La quantité doit être au moins 1")
    if not 0 <= remise_pct <= 50:
        raise ValueError("La remise doit être comprise entre 0 et 50 %")
    return round(prix_unitaire * quantite * (1 - remise_pct / 100))


def convertir_volume_en_mo(volume):
    """Convertit '500 Mo', '1,5 Go' ou '2Go' en mégaoctets (1 Go = 1024 Mo)."""
    m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(Mo|Go)\s*", str(volume), re.IGNORECASE)
    if not m:
        raise ValueError(f"Volume illisible : {volume}")
    valeur = float(m.group(1).replace(",", "."))
    return int(valeur * 1024) if m.group(2).lower() == "go" else int(valeur)
