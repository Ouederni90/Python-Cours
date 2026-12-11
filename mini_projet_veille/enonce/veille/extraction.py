"""
extraction.py – ÉTAPE 1 : récupérer les prix du gazole.

Deux sources possibles, même format de sortie (une liste de dictionnaires,
un dictionnaire = une station) :

    - extraire()          interroge l'API officielle (📌 Rappel J1 : requests + JSON) ;
    - collecte_simulee()  fabrique une collecte réaliste quand l'API est injoignable
                          (salle sans Internet) : c'est le « mode secours ».

Exemple d'élément renvoyé :
    {"id": 69001001, "ville": "LYON", "code_departement": "69",
     "gazole_prix": 1.689, "gazole_maj": "2026-12-07T06:12:00+00:00"}
"""
import json
import logging
import random
from datetime import datetime, timezone
from pathlib import Path

import requests

from config import (DEPARTEMENT, FICHIER_SECOURS, LIMITE, MODE_SECOURS,
                           TIMEOUT, URL)

def lire_fichier_collecte(fichier: Path) -> list[dict]:
    """Lit un fichier JSON de collecte et renvoie la liste des stations.
    Les fichiers de data/historique/ ont la même structure que la réponse de
    l'API : la liste des stations est rangée sous la clé "results".

    Paramètres
    ----------
    fichier : Path
        Chemin du fichier JSON.

    Retour
    ------
    list[dict] : une station par élément.
    """
    with open(fichier, encoding="utf-8") as f:     # with : le fichier est refermé automatiquement
        contenu = json.load(f)                      # 📌 Rappel J1 : json.load lit un fichier JSON
    return contenu["results"]


def collecte_simulee(fichier_depart: Path = FICHIER_SECOURS,
                     part_changements: float = 0.3) -> list[dict]:
    """Simule une collecte : environ 30 % des stations changent de prix maintenant.

    On repart du dernier fichier d'historique (7 décembre). Pour chaque station
    ayant un prix, on tire au hasard si elle change ; si oui, le prix varie de
    0,3 à 2 centimes et la date de mise à jour devient l'heure actuelle.

    Paramètres
    ----------
    fichier_depart : Path
        Collecte servant de point de départ.
    part_changements : float
        Probabilité qu'une station change de prix (0.3 = 30 %).

    Retour
    ------
    list[dict] : même format que la réponse de l'API.
    """
    stations = lire_fichier_collecte(fichier_depart)
    maintenant = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")  # format de l'API

    for station in stations:
        if station["gazole_prix"] is not None and random.random() < part_changements:
            sens = random.choice([-1, 1])                          # hausse ou baisse
            ecart = sens * random.uniform(0.003, 0.02)             # entre 0,3 et 2 centimes
            station["gazole_prix"] = round(station["gazole_prix"] + ecart, 3)
            station["gazole_maj"] = maintenant
    return stations


def extraire(departement: str = DEPARTEMENT, limite: int = LIMITE,
             secours: bool = MODE_SECOURS) -> tuple[list[dict], str]:
    """Interroge l'API carburants pour un département.

    Paramètres
    ----------
    departement : str
        Code du département, en texte (ex. "69").
    limite : int
        Nombre maximal de stations demandées (100 au plus pour cette API).
    secours : bool
        True : en cas d'échec réseau, on bascule sur collecte_simulee().
        False : l'erreur remonte (comportement souhaité en production).

    Retour
    ------
    tuple (stations, mode)
        stations : list[dict] – une station par élément ;
        mode     : "api" ou "secours", pour savoir d'où viennent les données.
    """
    # TODO 1.1 – Compléter le dictionnaire des paramètres de la requête
    #   - "where"  : filtre sur le département  → f'code_departement="{departement}"'
    #   - "select" : "id,ville,code_departement,gazole_prix,gazole_maj"
    #   - "limit"  : la variable limite
    params = {
        "where": f'code_departement="{departement}"',
        "select": "id,ville,code_departement,gazole_prix,gazole_maj",
        "limit": 100,
    }
    try:
        # TODO 1.2 – Appeler l'API avec requests.get (URL, params, timeout=TIMEOUT),
        #            lever une erreur si le code HTTP est mauvais,
        #            puis renvoyer (liste sous la clé "results", "api")
        # 💡 requests.get(...), .raise_for_status(), .json()   (📌 Rappel J1)
        reponse = requests.get (URL, params, timeout=TIMEOUT), 
        return "results", "api"
    except requests.RequestException as erreur:  # coupure réseau, délai dépassé, erreur HTTP…
        if not secours:
            raise                                 # CODE FOURNI : l'erreur remonte jusqu'à main.py
        logging.warning("API indisponible (%s) : mode secours", type(erreur).__name__)
        return collecte_simulee(), "secours"


if __name__ == "__main__":
    # Test du module seul :  python -m veille.extraction
    stations, mode = extraire()                   # une fonction peut renvoyer 2 valeurs
    print(f"Mode : {mode} – {len(stations)} stations")
    print("Première station :", stations[0])
