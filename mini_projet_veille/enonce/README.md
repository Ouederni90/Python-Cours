# Mini-projet Jour 5 – Veille des prix du gazole (version scripts et modules) – ÉNONCÉ

**Question métier :** comment évoluent les prix du gazole dans le Rhône, et quelles stations faut-il surveiller ?
Le programme collecte les prix (API carburants), les stocke **sans doublons** dans MySQL, puis produit un tableau de bord. Il peut se lancer chaque jour, sans intervention, avec le Planificateur de tâches.

## Arborescence

```
mini_projet_veille/
├── main.py              ← point d'entrée : enchaîne les étapes
├── lancer_veille.bat    ← lancement par le Planificateur de tâches Windows
├── data/historique/     ← 7 collectes simulées (1er au 7 décembre 2026)
├── sorties/             ← créé automatiquement : veille.log, figures/, alertes.csv, carburants.db
└── veille/              ← le package : un module par étape
    ├── __init__.py
    ├── config.py          paramètres (constantes)
    ├── journal.py         journal d'exécution (logging)
    ├── extraction.py      ÉTAPE 1 – API ou collecte simulée
    ├── transformation.py  ÉTAPE 2 – nettoyage pandas
    ├── stockage.py        ÉTAPE 3 – base MySQL, INSERT IGNORE
    ├── historique.py      ÉTAPE 4 – rejouer l'historique (Path.glob)
    ├── analyse.py         ÉTAPE 5 – variations, KPI, alertes
    └── visualisation.py   ÉTAPE 6 – tableau de bord 2 × 2
```

## Les règles d'écriture du projet

| Règle | Pourquoi |
|---|---|
| Uniquement des **fonctions**, aucune classe | On reste dans les notions des Jours 1 à 4. On *utilise* des objets fournis par les bibliothèques (`DataFrame`, `Path`, moteur SQLAlchemy, figure Matplotlib), on n'en crée pas. |
| Une fonction = une tâche, avec **paramètres** en entrée et **`return`** en sortie | On peut tester chaque fonction seule ; aucune variable globale modifiée en cachette. |
| Paramètres réglables dans `config.py`, en MAJUSCULES | Un seul fichier à modifier pour changer de département ou de seuil. |
| Une **docstring** par module et par fonction (Paramètres / Retour) | Le code s'explique lui-même : `help(transformer)` affiche la docstring. |
| **Annotations de type** : `def transformer(stations: list[dict]) -> pd.DataFrame` | Indiquent ce qu'on attend et ce qu'on renvoie. Python ne les vérifie pas : c'est de la documentation, que VS Code exploite (autocomplétion). |
| Repères `📌 Rappel Jx` | Renvoient à la notion vue les jours précédents. |
| Bloc `if __name__ == "__main__":` en bas des modules | Code de test exécuté seulement quand on lance le module lui-même, jamais lors d'un `import`. |
| Imports absolus `from veille.xxx import yyy` | Lancer depuis le dossier du projet : `python main.py` ou `python -m veille.xxx`. |

## Installation

```bash
pip install requests pandas matplotlib sqlalchemy pymysql
```
Mot de passe MySQL : donné au lancement, **après la commande** (`python main.py tout MonMotDePasse`), lu avec **`sys.argv`** dans `main.py`. L'utilisateur (`formation`) est réglé dans `veille/config.py` (`MYSQL_UTILISATEUR`).
Sans MySQL : dans `veille/config.py`, mettre `UTILISER_MYSQL = False` (base SQLite `sorties/carburants.db`).
Sans Internet : `MODE_SECOURS = True` simule une collecte à partir du 7 décembre.

## Lancement (terminal ouvert dans ce dossier, `.venv` activé)

| Commande | Effet |
|---|---|
| `python main.py historique ****` | Charge les 7 fichiers de `data/historique/` (avec MySQL, ajouter le mot de passe `****` après chaque commande) |
| `python main.py collecte` | Une collecte (API → base) – commande utilisée par le Planificateur |
| `python main.py rapport` | Analyse + `sorties/figures/supervision.png` + `sorties/alertes.csv` (liste des alertes, s'ouvre dans Excel) |
| `python main.py tout` | Les trois, dans l'ordre |
| `python -m veille.transformation` | Teste un module seul (même principe pour les autres) |

Résultats attendus en mode secours : `historique` → 37 stations, 168 lignes (37 insérées le 1er décembre, puis 18 à 26 par jour) ; `tout` → environ 178 lignes, environ 140 changements, une douzaine d’alertes (la collecte simulée est tirée au hasard). Relancer `python main.py historique` : « 0 insérées » pour chaque fichier.

## Travail à faire (≈ 2 h 30, projet individuel)

**Projet individuel :** l'entraide entre voisins est autorisée, mais **chacun complète et rend son propre code**.
Le code à compléter est signalé par `# TODO x.y` et `___`. Tout le reste est **fourni** : lisez-le, il sert de modèle.
Après chaque module, **testez-le seul** (`python -m veille.<module>`) avant de passer au suivant.

### Feuille de route (13h50 – 16h20)

| # | Durée | Étape | Fichier | À compléter | Rappel | Test |
|---|---|---|---|---|---|---|
| 0 | 10 min | Découvrir | tous | Ouvrir `enonce/` dans VS Code, lire l'arborescence, `config.py` et `journal.py` (fournis) ; repérer les `TODO` | | `python -m veille.journal` |
| 1 | 10 min | Extraire | `extraction.py` | TODO 1.x : appel de l'API | J1 | `python -m veille.extraction` |
| 2 | 15 min | Transformer | `transformation.py` | TODO 2.x : nettoyage pandas | J2–J3 | `python -m veille.transformation` |
| 3 | 20 min | Stocker | `stockage.py` | TODO 3.x : charger / relire la base | J5 | `python -m veille.stockage ****` |
| 4 | 15 min | Historique | `historique.py` | TODO 4.x : `Path.glob` + réutilisation des fonctions | J5 | `python -m veille.historique` |
| 5 | 20 min | Analyser | `analyse.py` | TODO 5.x : `groupby`, `diff`, KPI, alertes | J3 | `python -m veille.analyse` (1 alerte attendue) |
| — | 10 min | ☕ Pause | | | | |
| 6 | 20 min | Visualiser | `visualisation.py` | TODO 6.x : ① histogramme et ④ camembert (② boîtes à moustaches et ③ camembert fournis, à prendre pour modèle) | J4 | via l'étape 7 |
| 7 | 15 min | Assembler | `main.py` | TODO 7.x : orchestrer les étapes | J5 | `python main.py tout ****` (vérifier `supervision.png` et `alertes.csv`), puis relancer `python main.py historique ****` |
| 8 | 10 min | Planifier | `lancer_veille.bat` | Vérifier le chemin de Python, double-cliquer, lire `sorties/veille.log` ; créer la tâche planifiée | J5 | `schtasks /Run …` |

Total : 135 min de travail + 10 min de pause = 2 h 25 (5 min de marge).

### Bloqué ? Les erreurs fréquentes

Lire la **dernière ligne** de l'erreur. Toujours bloqué ? Appeler la formatrice ou ouvrir `corrige/`.

| Message | Que faire |
|---|---|
| `NameError: name '___' is not defined` | Il reste un trou dans la fonction appelée (le message indique le fichier et la ligne) |
| `ModuleNotFoundError: No module named 'veille'` | Terminal ouvert dans le mauvais dossier → `cd mini_projet_veille\enonce`, puis `python -m …` |
| `ValueError: Mot de passe MySQL manquant` | Ajouter le mot de passe après la commande (`python main.py tout ****`), ou `UTILISER_MYSQL = False` |
| 0 fichier trouvé / `FileNotFoundError` | Vérifier `data/historique/` et les chemins de `config.py` |
| « API indisponible : mode secours » dans le log | Normal hors ligne : la collecte est simulée (`MODE_SECOURS = True`) |

### Restitution

**3 ou 4 volontaires, 3 min chacun**, avec `sorties/figures/supervision.png` : un chiffre clé (le plus parlant), le tableau de bord commenté, une alerte **lue dans `sorties/alertes.csv`** (station, écart, heure : erreur de saisie ou vraie hausse ?).
**Obligatoire :** `sorties/alertes.csv` est écrit par `python main.py rapport` (fonction `exporter_alertes()` de `analyse.py`, fournie : aucun code à écrire). Vérifier qu'il existe avant la restitution ; il est trié de la plus forte à la plus faible variation.
**Pour tous :** déposer son `supervision.png`.

**Bonus (pour les plus rapides) :** ajouter dans `analyse.py` une fonction `alertes_par_ville(alertes)` (nombre d'alertes par ville) et écrire son résultat dans le journal depuis `main.py`.

## Planification (Windows)

1. Vérifier le chemin de Python et remplacer `ADAPTER` par le mot de passe MySQL dans `lancer_veille.bat` (écrit en clair : garder le fichier dans un dossier personnel).
2. Double-cliquer sur `lancer_veille.bat` : une ligne « Collecte » doit apparaître dans `sorties/veille.log`.
3. Créer la tâche : `schtasks /Create /TN "VeilleCarburants" /SC DAILY /ST 07:00 /TR "C:\chemin\vers\lancer_veille.bat"`
4. Tester : `schtasks /Run /TN "VeilleCarburants"`, puis relire le journal.
