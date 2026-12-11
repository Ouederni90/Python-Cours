"""
transformation.py – ÉTAPE 2 : transformer la liste brute en DataFrame propre.

Entrée  : liste de dictionnaires (sortie de extraction.py).
Sortie  : DataFrame dont les colonnes sont EXACTEMENT celles de la table
          prix_gazole, dans le même ordre (config.COLONNES).

Toutes les opérations utilisées ici ont été vues aux Jours 2 et 3.
"""
from datetime import date

import pandas as pd

from config import COLONNES


def transformer(stations: list[dict], date_collecte: date | None = None) -> pd.DataFrame:
    """Nettoie les stations et ajoute la date de collecte.

    Étapes :
        1. liste de dictionnaires → DataFrame ;
        2. renommer "id" en "station_id" (nom de la colonne en base) ;
        3. retirer les stations sans prix ou sans date de mise à jour ;
        4. typer : prix en nombre, date de mise à jour en datetime SANS fuseau
           (MySQL DATETIME ne stocke pas le fuseau) ;
        5. normaliser la ville : " LYON " → "Lyon" ;
        6. ajouter la date de collecte (aujourd'hui par défaut).

    Paramètres
    ----------
    stations : list[dict]
        Stations renvoyées par extraire() ou lues dans un fichier d'historique.
    date_collecte : date ou None
        Date à enregistrer. None = aujourd'hui. Pour l'historique, on passe
        la date lue dans le nom du fichier.

    Retour
    ------
    pd.DataFrame aux colonnes de config.COLONNES.

    Exemple
    -------
    >>> df = transformer([{"id": 1, "ville": " LYON ", "code_departement": "69",
    ...                    "gazole_prix": 1.7, "gazole_maj": "2026-12-01T06:00:00+00:00"}])
    >>> df.loc[0, "ville"]
    'Lyon'
    """
    # TODO 2.1 – Créer le DataFrame et renommer la colonne "id" en "station_id"
    df = transformer(stations, "id", "station_id")
    df= pd.DataFrame()

    # TODO 2.2 – Supprimer les lignes sans "gazole_prix" ou sans "gazole_maj"   (📌 Rappel J3)
    df = ___

    # TODO 2.3 – Typer les colonnes
    #   - gazole_prix : nombre          💡 pd.to_numeric(..., errors="coerce")
    #   - gazole_maj  : date sans fuseau 💡 pd.to_datetime(..., utc=True).dt.tz_localize(None)
    df["gazole_prix"] = ___
    df["gazole_maj"] = ___

    # TODO 2.4 – Ville : retirer les espaces autour et mettre une majuscule initiale
    # 💡 .str.strip() puis .str.title()
    df["ville"] = ___

    # CODE FOURNI – date de collecte (aujourd'hui par défaut)
    if date_collecte is None:
        date_collecte = pd.Timestamp.now().date()
    df["date_collecte"] = date_collecte

    # TODO 2.5 – Renvoyer uniquement les colonnes de COLONNES, dans cet ordre
    return ___


if __name__ == "__main__":
    # Test du module seul :  python -m veille.transformation
    from config import FICHIER_SECOURS
    from extraction import lire_fichier_collecte

    brut = lire_fichier_collecte(FICHIER_SECOURS)
    propre = transformer(brut)
    print(f"{len(brut)} stations lues → {len(propre)} lignes gardées")
    print(propre.dtypes)
    print(propre.head())
