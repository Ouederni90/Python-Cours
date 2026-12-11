"""
visualisation.py – ÉTAPE 6 : tableau de bord 2 × 2 enregistré en image.

Une fonction par graphique : chacune reçoit la case (« ax ») où dessiner.
La fonction tableau_de_bord() crée la figure, appelle les 4 fonctions puis
enregistre l'image (sorties/figures/supervision.png).

    ① tracer_histogramme()   histogramme des variations, seuils d'alerte en pointillés
    ② tracer_boites()        boîtes à moustaches : prix des 5 villes les plus actives
    ③ tracer_sens()          camembert : hausses / baisses
    ④ tracer_moments()       camembert : changements par moment de la journée

📌 Rappel J4 : fig, axes = plt.subplots(2, 2) → axes[ligne, colonne]
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")          # dessin SANS fenêtre : indispensable pour le Planificateur de tâches
import matplotlib.pyplot as plt   # noqa: E402  (import après matplotlib.use, volontairement)
import pandas as pd               # noqa: E402

from veille.config import DOSSIER_FIGURES, SEUIL_ALERTE   # noqa: E402

# Découpage de la journée pour le camembert ④ : bornes en heures et noms des tranches
BORNES_HEURES = [0, 6, 12, 18, 24]
MOMENTS = ["nuit (0-6 h)", "matin (6-12 h)", "après-midi (12-18 h)", "soir (18-24 h)"]


def tracer_histogramme(ax, changements: pd.DataFrame, seuil: float = SEUIL_ALERTE) -> None:
    """① Histogramme des variations en centimes, avec les seuils d'alerte.

    Les barres situées au-delà des pointillés rouges sont les alertes.
    """
    # TODO 6.1 – Histogramme des variations EN CENTIMES (× 100), 30 classes, couleur "steelblue"
    # 💡 ax.hist(serie, bins=30, color=...)
    ___
    # TODO 6.2 – Deux lignes verticales rouges en pointillés à -seuil et +seuil (en centimes)
    # 💡 ax.axvline(x, color="red", linestyle="--")  ; label="seuil d'alerte" sur la 2e
    ___
    ___
    ax.set_title("① Variations de prix (histogramme)")
    ax.set_xlabel("variation (centimes)")
    ax.set_ylabel("nombre de changements")
    ax.legend()


def tracer_boites(ax, prix: pd.DataFrame, kpi: pd.DataFrame, nb_villes: int = 5) -> None:
    """② Boîtes à moustaches : dispersion des prix dans les villes les plus actives.

    Lecture d'une boîte : trait central = médiane ; boîte = 50 % des prix du milieu
    (du 1er au 3e quartile) ; moustaches = étendue normale ; points isolés = valeurs atypiques.
    """
    # Villes les plus actives = somme des changements de leurs stations (📌 Rappel J3 : groupby)
    villes = kpi.groupby("ville")["nb_changements"].sum().nlargest(nb_villes).index
    # Une série de prix par ville : boxplot() dessine une boîte par élément de la liste
    donnees = [prix.loc[prix["ville"] == ville, "gazole_prix"] for ville in villes]
    ax.boxplot(donnees)
    ax.set_xticks(range(1, len(villes) + 1), villes, rotation=20)   # boîtes numérotées 1, 2, 3…
    ax.set_title(f"② Prix dans les {nb_villes} villes les plus actives (boîtes à moustaches)")
    ax.set_ylabel("€ / litre")


def tracer_sens(ax, changements: pd.DataFrame) -> None:
    """③ Camembert : part des hausses et des baisses de prix."""
    hausses = (changements["variation"] > 0).sum()      # True compte pour 1 : sum() = nombre de True
    baisses = (changements["variation"] < 0).sum()
    ax.pie([hausses, baisses], labels=["hausses", "baisses"],
           colors=["indianred", "seagreen"],
           autopct="%1.0f %%",          # pourcentage affiché dans chaque part, sans décimale
           startangle=90)               # première part en haut
    ax.set_title("③ Hausses ou baisses ?")


def tracer_moments(ax, changements: pd.DataFrame) -> None:
    """④ Camembert : à quel moment de la journée les prix changent-ils ?"""
    # pd.cut range chaque heure dans une tranche ; right=False : 6 h appartient au « matin »
    # TODO 6.3 – Ranger chaque heure dans une tranche de la journée, puis compter par tranche
    # 💡 pd.cut(serie, bins=BORNES_HEURES, labels=MOMENTS, right=False)
    #    puis .value_counts().reindex(MOMENTS)  (reindex : tranches dans l'ordre de la journée)
    moments = ___
    par_moment = ___
    # TODO 6.4 – Camembert : valeurs, étiquettes, pourcentages (modèle : tracer_sens ci-dessus)
    ___
    ax.set_title("④ Moment des mises à jour (UTC)")


def tableau_de_bord(prix: pd.DataFrame, changements: pd.DataFrame, kpi: pd.DataFrame,
                    alertes: pd.DataFrame,
                    fichier: Path = DOSSIER_FIGURES / "supervision.png") -> Path:
    """Assemble les 4 graphiques et enregistre l'image.

    Retour
    ------
    Path : chemin de l'image enregistrée.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    tracer_histogramme(axes[0, 0], changements)
    tracer_boites(axes[0, 1], prix, kpi)
    tracer_sens(axes[1, 0], changements)
    tracer_moments(axes[1, 1], changements)

    fig.suptitle(f"Supervision des prix du gazole – {prix['station_id'].nunique()} stations, "
                 f"{len(changements)} changements, {len(alertes)} alertes", fontsize=14)
    fig.tight_layout()

    fichier.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fichier, dpi=120)
    plt.close(fig)                 # libère la mémoire (important si le script tourne souvent)
    return fichier
