"""
stockage.py – ÉTAPE 3 : enregistrer les prix dans la base, sans doublons.

Principe anti-doublons :
    La table prix_gazole a pour clé primaire (station_id, gazole_maj).
    Un prix inchangé revient avec la même clé → il est IGNORÉ grâce à
    « INSERT IGNORE » (MySQL) ou « INSERT OR IGNORE » (SQLite).
    On peut donc relancer la collecte autant de fois qu'on veut :
    l'historique ne contient jamais deux fois la même ligne.

Fonctions :
    connexion()     → moteur SQLAlchemy + bon mot-clé INSERT selon la base
    creer_table()   → crée prix_gazole si elle n'existe pas
    charger()       → ajoute les lignes nouvelles, renvoie leur nombre
    lire_prix()     → relit toute la table dans un DataFrame
    compter_lignes()→ nombre de lignes et de stations en base

Prérequis : pip install sqlalchemy pymysql
            Utilisateur MySQL : MYSQL_UTILISATEUR dans config.py.
            Mot de passe : 2e argument de main.py (lu dans sys.argv, puis transmis à connexion()).
"""
import pandas as pd
from sqlalchemy import create_engine, text

from veille.config import (DOSSIER_SORTIES, MYSQL_BASE, MYSQL_HOTE,
                           MYSQL_UTILISATEUR, TABLE, TABLE_TRANSIT,
                           UTILISER_MYSQL)

# Requête de création : texte SQL rangé dans une constante (lisible, réutilisable)
SQL_CREER_TABLE = f"""
CREATE TABLE IF NOT EXISTS {TABLE} (
    station_id        BIGINT       NOT NULL,
    ville             VARCHAR(100),
    code_departement  VARCHAR(3),
    gazole_prix       DECIMAL(5,3),
    gazole_maj        DATETIME     NOT NULL,
    date_collecte     DATE         NOT NULL,
    PRIMARY KEY (station_id, gazole_maj)
)"""


def connexion(utilisateur: str = MYSQL_UTILISATEUR, mot_de_passe: str | None = None,
              utiliser_mysql: bool = UTILISER_MYSQL):
    """Ouvre la connexion à la base.

    Paramètres
    ----------
    utilisateur : str
        Compte MySQL (MYSQL_UTILISATEUR de config.py).
    mot_de_passe : str ou None
        Mot de passe MySQL (2e argument de main.py, lu dans sys.argv). Jamais écrit dans le code.
    utiliser_mysql : bool
        True : base MySQL locale. False : fichier SQLite (utilisateur et
        mot de passe ignorés).

    Retour
    ------
    tuple (engine, insert_ignore)
        engine        : moteur SQLAlchemy (objet fourni par la bibliothèque) ;
        insert_ignore : "INSERT IGNORE" (MySQL) ou "INSERT OR IGNORE" (SQLite).

    Erreur
    ------
    ValueError si MySQL est utilisé sans mot de passe.
    """
    if utiliser_mysql:
        if mot_de_passe is None:                    # mot de passe oublié dans la commande
            raise ValueError("Mot de passe MySQL manquant : ajoutez-le après la commande "
                             "(python main.py tout MonMotDePasse)")
        url = (f"mysql+pymysql://{utilisateur}:{mot_de_passe}"
               f"@{MYSQL_HOTE}/{MYSQL_BASE}")
        return create_engine(url), "INSERT IGNORE"

    DOSSIER_SORTIES.mkdir(parents=True, exist_ok=True)
    fichier_db = (DOSSIER_SORTIES / "carburants.db").as_posix()  # as_posix : / même sous Windows
    return create_engine(f"sqlite:///{fichier_db}"), "INSERT OR IGNORE"


def creer_table(engine) -> None:
    """Crée la table prix_gazole si elle n'existe pas encore (sans effet sinon).

    Paramètres
    ----------
    engine : moteur SQLAlchemy renvoyé par connexion().
    """
    with engine.begin() as conn:                # begin() : transaction validée à la fin du bloc
        conn.execute(text(SQL_CREER_TABLE))     # text() : exécuter une requête SQL écrite à la main


def charger(df: pd.DataFrame, engine, insert_ignore: str) -> int:
    """Ajoute à prix_gazole les lignes de df qui n'y sont pas encore.

    Deux temps :
        1. df est écrit dans une table de transit (remplacée à chaque appel) ;
        2. une requête copie la transit dans prix_gazole en ignorant les
           lignes dont la clé primaire existe déjà.

    Paramètres
    ----------
    df : pd.DataFrame
        Données propres (sortie de transformer()).
    engine : moteur SQLAlchemy.
    insert_ignore : str
        Mot-clé renvoyé par connexion().

    Retour
    ------
    int : nombre de lignes réellement ajoutées (0 si tout était déjà en base).
    """
    sql = (f"{insert_ignore} INTO {TABLE} "
           "SELECT station_id, ville, code_departement, "
           "gazole_prix, gazole_maj, date_collecte "
           f"FROM {TABLE_TRANSIT}")
    with engine.begin() as conn:
        # TODO 3.1 – Écrire df dans la table TABLE_TRANSIT (remplacée si elle existe, sans l'index)
        # 💡 df.to_sql(nom_table, conn, if_exists=..., index=...)   (📌 Rappel J2)
        ___
        # TODO 3.2 – Exécuter la requête sql      💡 conn.execute(text(...))
        resultat = ___
    return resultat.rowcount                       # nombre de lignes insérées


def lire_prix(engine) -> pd.DataFrame:
    """Relit toute la table prix_gazole.

    Retour
    ------
    pd.DataFrame avec les dates converties en datetime et le prix en float
    (MySQL renvoie le type DECIMAL, peu pratique pour les calculs).
    """
    # TODO 3.3 – Lire toute la table TABLE avec pd.read_sql,
    #            en convertissant "gazole_maj" et "date_collecte" en dates (parse_dates=[...])
    prix = ___
    # TODO 3.4 – Convertir gazole_prix en float     💡 .astype(float)
    prix["gazole_prix"] = ___
    return prix


def compter_lignes(engine) -> tuple[int, int]:
    """Renvoie (nombre de lignes, nombre de stations distinctes) de la table."""
    resultat = pd.read_sql(f"SELECT COUNT(*) AS nb_lignes, "
                           f"COUNT(DISTINCT station_id) AS nb_stations FROM {TABLE}", engine)
    return int(resultat.loc[0, "nb_lignes"]), int(resultat.loc[0, "nb_stations"])


if __name__ == "__main__":
    # Test du module seul :  python -m veille.stockage MonMotDePasse
    import sys
    # sys.argv = ["…stockage.py", "MonMotDePasse"] → le mot de passe est sys.argv[1]
    mot_de_passe = sys.argv[1] if len(sys.argv) > 1 else None
    engine, insert_ignore = connexion(MYSQL_UTILISATEUR, mot_de_passe)
    creer_table(engine)
    lignes, stations = compter_lignes(engine)
    print(f"Connexion OK – {lignes} lignes, {stations} stations dans {TABLE}")
