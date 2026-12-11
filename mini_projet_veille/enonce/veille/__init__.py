"""
Package « veille » – Mini-projet Jour 5 : veille des prix du gazole.

Un package est simplement un DOSSIER qui contient un fichier __init__.py.
Grâce à ce fichier, Python accepte les imports du type :

    from veille.transformation import transformer

Le pipeline est découpé en un module (= un fichier .py) par étape :

    config.py         paramètres du projet (constantes)
    journal.py        configuration du journal (logging)
    extraction.py     ÉTAPE 1 – lire l'API (ou simuler une collecte)
    transformation.py ÉTAPE 2 – nettoyer les données avec pandas
    stockage.py       ÉTAPE 3 – écrire / relire la base MySQL
    historique.py     ÉTAPE 4 – rejouer les 7 jours d'historique (Path.glob)
    analyse.py        ÉTAPE 5 – variations, KPI, alertes
    visualisation.py  ÉTAPE 6 – tableau de bord 2 × 2

Règle du projet : uniquement des FONCTIONS (aucune classe).
Chaque fonction reçoit ce dont elle a besoin en paramètres et renvoie
son résultat : pas de variable globale modifiée en cachette.
"""
