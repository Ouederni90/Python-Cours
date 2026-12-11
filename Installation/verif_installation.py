"""Vérification de l'environnement — formation « Analyse de données avec Python ».
Usage : python verif_installation.py   (depuis le dossier Installation, venv activé)
"""
import importlib, sys, tempfile, time
from pathlib import Path

OK, KO, WARN = "[OK]  ", "[KO]  ", "[!!]  "
erreurs = 0

def titre(t): print(f"\n=== {t} ===")

titre("1. Python")
v = sys.version_info
print((OK if (3, 10) <= v[:2] <= (3, 12) else WARN) + f"Python {v.major}.{v.minor}.{v.micro}  ({sys.executable})")
if sys.prefix == sys.base_prefix:
    print(WARN + "Aucun environnement virtuel actif (venv conseillé)")

titre("2. Modules")
MODULES = [  # (import, nom pip, jours)
    ("numpy", "numpy", "J1-J5"), ("pandas", "pandas", "J2-J5"),
    ("matplotlib", "matplotlib", "J4-J5"), ("seaborn", "seaborn", "J4"),
    ("scipy", "scipy", "J5"), ("sklearn", "scikit-learn", "J5"),
    ("joblib", "joblib", "J5"), ("requests", "requests", "J1, J2, J5"),
    ("pyarrow", "pyarrow", "J2-J5 (Parquet)"), ("openpyxl", "openpyxl", "J2 (Excel)"),
    ("ipykernel", "ipykernel", "tous (notebooks)"),
]
for imp, pip, jours in MODULES:
    try:
        m = importlib.import_module(imp)
        print(OK + f"{pip:<13} {getattr(m, '__version__', '?'):<10} {jours}")
    except ImportError:
        erreurs += 1
        print(KO + f"{pip:<13} MANQUANT   → pip install {pip}")

titre("3. Tests fonctionnels")
def test(nom, f):
    global erreurs
    try:
        r = f(); print(OK + nom + (f" — {r}" if r else ""))
    except Exception as e:
        erreurs += 1; print(KO + f"{nom} — {type(e).__name__}: {e}")

def t_parquet_excel():
    import pandas as pd
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    with tempfile.TemporaryDirectory() as d:
        df.to_parquet(Path(d) / "t.parquet"); pd.read_parquet(Path(d) / "t.parquet")
        df.to_excel(Path(d) / "t.xlsx", index=False)
def t_graphique():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt, seaborn as sns
    sns.barplot(x=["a", "b"], y=[1, 2]); plt.close("all")
def t_sklearn():
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from scipy.stats import mannwhitneyu
    X = np.random.rand(50, 2); y = (X[:, 0] > .5).astype(int)
    LogisticRegression().fit(X, y); mannwhitneyu(X[:, 0], X[:, 1])
def t_joblib():
    from joblib import Parallel, delayed
    import os
    Parallel(n_jobs=2)(delayed(abs)(-i) for i in range(4))
    return f"{os.cpu_count()} cœurs"
def t_api():
    import requests
    url = ("https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
           "prix-des-carburants-en-france-flux-instantane-v2/records?limit=1")
    r = requests.get(url, timeout=10); r.raise_for_status()
    return f"HTTP {r.status_code}"

test("Parquet + Excel (pyarrow, openpyxl)", t_parquet_excel)
test("Graphiques (matplotlib, seaborn)", t_graphique)
test("Modélisation (scikit-learn, scipy)", t_sklearn)
test("Parallélisation (joblib)", t_joblib)
try:
    t0 = time.perf_counter(); r = t_api()
    print(OK + f"Accès API data.economie.gouv.fr — {r} ({time.perf_counter()-t0:.1f} s)")
except Exception as e:
    print(WARN + f"API inaccessible ({type(e).__name__}) — les notebooks basculent sur stations_carburants_secours.json")

titre("4. Données")
racine = Path(__file__).resolve().parent.parent
for j in range(1, 6):
    d = racine / f"Notebooks Jour {j}" / "data" / "olist"
    n = len(list(d.glob("*.csv"))) if d.exists() else 0
    print((OK if n == 9 else KO) + f"Jour {j} : {n}/9 fichiers Olist")
    erreurs += n != 9

titre("Bilan")
print("✅ Environnement prêt pour les 5 jours." if erreurs == 0
      else f"❌ {erreurs} problème(s) — voir les lignes [KO] et le guide.")
