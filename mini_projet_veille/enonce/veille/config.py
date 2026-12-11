"""
config.py – Paramètres du projet (aucune fonction ici, que des constantes).

Pourquoi un module de configuration ?
    Toutes les valeurs « réglables » sont rassemblées au même endroit.
    Pour changer de département ou de seuil d'alerte, on modifie CE fichier
    et rien d'autre. Les autres modules les importent :

        from veille.config import DEPARTEMENT, SEUIL_ALERTE

Convention Python : une constante s'écrit EN_MAJUSCULES (on ne la modifie pas
pendant l'exécution).
"""
from pathlib import Path

# --------------------------------------------------------------------------
# Chemins – toujours relatifs au PROJET, jamais au dossier courant.
# --------------------------------------------------------------------------
# __file__ = chemin de ce fichier (…/veille/config.py)
# .resolve() = chemin absolu ; .parent = dossier veille/ ; .parent.parent = dossier du projet
# 📌 Rappel J5 (diapo Path.glob) : l'opérateur / assemble des chemins sous Windows comme sous Mac.
DOSSIER_PROJET = Path(__file__).resolve().parent.parent
DOSSIER_HISTO = DOSSIER_PROJET / "data" / "historique"   # 7 collectes simulées (1 fichier par jour)
DOSSIER_SORTIES = DOSSIER_PROJET / "sorties"              # journal, base SQLite, figures
DOSSIER_FIGURES = DOSSIER_SORTIES / "figures"
FICHIER_JOURNAL = DOSSIER_SORTIES / "veille.log"
FICHIER_SECOURS = DOSSIER_HISTO / "collecte_2026-12-07.json"   # point de départ du mode secours

# --------------------------------------------------------------------------
# API « Prix des carburants en France – flux instantané » (vue au Jour 1)
# --------------------------------------------------------------------------
URL = ("https://data.economie.gouv.fr/api/explore/v2.1/"
       "catalog/datasets/prix-des-carburants-en-france-"
       "flux-instantane-v2/records")
DEPARTEMENT = "69"     # département surveillé (texte : "01" ≠ 1)
LIMITE = 100           # nombre maximal de stations renvoyées par l'API en un appel
TIMEOUT = 30           # secondes : on n'attend jamais l'API indéfiniment
MODE_SECOURS = True    # True : si l'API ne répond pas, on simule une collecte (salle hors ligne)

# --------------------------------------------------------------------------
# Base de données
# --------------------------------------------------------------------------
UTILISER_MYSQL = True                    # False = repli SQLite (fichier sorties/carburants.db)
MYSQL_UTILISATEUR = "formation"
MYSQL_HOTE = "localhost:3306"
MYSQL_BASE = "carburants"
# Mot de passe : PAS ici. Il est donné au lancement, après la commande :
#   python main.py collecte MonMotDePasse      (lu dans sys.argv par main.py)
TABLE = "prix_gazole"
TABLE_TRANSIT = "transit_gazole"         # table temporaire utilisée par charger()

# Ordre des colonnes de la table prix_gazole
COLONNES = ["station_id", "ville", "code_departement",
            "gazole_prix", "gazole_maj", "date_collecte"]

# --------------------------------------------------------------------------
# Collecte en boucle et supervision
# --------------------------------------------------------------------------
NB_COLLECTES = 1       # 1 pour le Planificateur de tâches ; 3 en salle pour tester la boucle
PAUSE = 60             # secondes entre deux collectes
SEUIL_ALERTE = 0.03    # une variation d'au moins 3 centimes (0,03 €) déclenche une alerte
