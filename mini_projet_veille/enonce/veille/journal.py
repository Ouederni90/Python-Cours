"""
journal.py – Configuration du journal d'exécution (module logging).

Pourquoi un journal ?
    Un script lancé par le Planificateur de tâches tourne SANS fenêtre :
    personne ne voit les print(). Le journal garde une trace datée de chaque
    exécution dans un fichier texte (sorties/veille.log).

On appelle configurer_journal() UNE SEULE FOIS, au début de main.py.
Ensuite, n'importe quel module écrit dans le journal avec :

    import logging
    logging.info("message")      # information
    logging.warning("message")   # anomalie non bloquante
    logging.exception("message") # erreur + trace complète (dans un except)
"""
import logging
from pathlib import Path

from veille.config import FICHIER_JOURNAL


def configurer_journal(fichier: Path = FICHIER_JOURNAL, console: bool = True) -> None:
    """Prépare le journal : écriture dans un fichier et, si demandé, à l'écran.

    Paramètres
    ----------
    fichier : Path
        Fichier texte du journal (créé s'il n'existe pas, complété sinon).
    console : bool
        True : les messages s'affichent aussi dans le terminal.

    Retour
    ------
    None (la fonction configure le module logging, elle ne renvoie rien).
    """
    fichier.parent.mkdir(parents=True, exist_ok=True)      # crée sorties/ si besoin

    destinations = [logging.FileHandler(fichier, encoding="utf-8")]   # 1) le fichier
    if console:
        destinations.append(logging.StreamHandler())                  # 2) l'écran

    logging.basicConfig(
        level=logging.INFO,                                  # on garde INFO, WARNING, ERROR
        format="%(asctime)s %(levelname)-8s %(message)s",    # date, niveau, message
        handlers=destinations,
        force=True,                                          # remplace une config précédente
    )


if __name__ == "__main__":
    # Test du module seul :  python -m veille.journal
    configurer_journal()
    logging.info("Test du journal : ce message doit apparaître à l'écran et dans %s", FICHIER_JOURNAL)
