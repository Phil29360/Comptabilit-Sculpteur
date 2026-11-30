import csv
import io
import json
import os

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

DATA_DIR = "data"
FICHIER_PARAMS = os.path.join(DATA_DIR, "parametres.json")
COLONNES = [
    "date",
    "description",
    "montant_ttc",
    "taux_tva",
    "montant_ht",
    "montant_tva",
]
COLONNES_PREVISIONS = COLONNES + ["type"]


def chemin(nom):
    return os.path.join(DATA_DIR, f"{nom}.csv")


def fichiers_presents():
    dossiers = [d for d in (DATA_DIR, ".") if os.path.isdir(d)]
    return sorted(
        (d, f)
        for d in dossiers
        for f in os.listdir(d)
        if f.lower().endswith(".csv") or f.lower().endswith(".json")
    )


def lire_parametres():
    params = {"assujetti_tva": False, "taux_tva_defaut": 0.0}
    if os.path.exists(FICHIER_PARAMS):
        try:
            with open(FICHIER_PARAMS, encoding="utf-8") as f:
                params.update(json.load(f))
        except Exception:
            pass
    return params


def ecrire_parametres(params):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(FICHIER_PARAMS, "w", encoding="utf-8") as f:
        json.dump(params, f, ensure_ascii=False, indent=2)


RENAME_COLONNES = {
    "description": "description",
    "libelle": "description",
    "libellé": "description",
    "montant": "montant_ttc",
    "montant ttc": "montant_ttc",
    "montant_ttc": "montant_ttc",
    "type": "type",
    "annee": "année",
    "an": "année",
    "categorie": "catégorie",
}


def normaliser_colonnes(df):
    df.columns = [str(col).strip().lstrip("\ufeff") for col in df.columns]
    renommage = {}
    for col in df.columns:
        cible = RENAME_COLONNES.get(col.lower().strip())
        if cible and cible not in df.columns:
            renommage[col] = cible
    return df.rename(columns=renommage)


def trouver_fichier(nom):
    fichier = chemin(nom)
    if os.path.exists(fichier):
        return fichier
    for dossier in (DATA_DIR, "."):
        if not os.path.isdir(dossier):
            continue
        candidats = sorted(
            f
            for f in os.listdir(dossier)
            if f.lower().endswith(".csv") and nom in f.lower()
        )
        if candidats:
            return os.path.join(dossier, candidats[-1])
    return fichier


@st.cache_data(show_spinner=False, ttl=2)
def charger(nom):
    fichier = trouver_fichier(nom)
    colonnes = COLONNES_PREVISIONS if nom == "previsions" else COLONNES
    if not os.path.exists(fichier):
        return pd.DataFrame(columns=colonnes)

    try:
        df = pd.read_csv(fichier, sep=None, engine="python", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(fichier, sep=None, engine="python", encoding="latin-1")
    df = normaliser_colonnes(df)

    if nom == "previsions":
        if "type" not in df.columns:
            df["type"] = "Dépense"
        else:
            type_normalise = df["type"].astype(str).str.strip().str.capitalize()
            df["type"] = type_normalise.where(
                type_normalise.isin(["Recette", "Dépense"]), "Dépense"
            )
        if ("date" not in df.columns or df["date"].isna().all()) and "année" in df.columns:
            annees = pd.to_numeric(df["année"], errors="coerce").astype("Int64")
            df["date"] = pd.to_datetime(annees.astype(str) + "-01-01", errors="coerce")
        if "montant_ttc" in df.columns and "montant_ht" not in df.columns:
            df["montant_ht"] = df["montant_ttc"]
            df["montant_tva"] = 0.0
            df["taux_tva"] = 0.0

    if "date" in df.columns:
        dates = pd.to_datetime(df["date"], errors="coerce")
        if dates.isna().all() and df["date"].notna().any():
            dates = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
        df["date"] = dates

    for col in ("montant_ttc", "taux_tva", "montant_ht", "montant_tva"):
        if col in df.columns:
            valeurs = df[col]
            if not pd.api.types.is_numeric_dtype(valeurs):
                valeurs = (
                    valeurs.astype(str)
                    .str.replace(" ", "", regex=False)
                    .str.replace(",", ".", regex=False)
                )
            df[col] = pd.to_numeric(valeurs, errors="coerce").fillna(0.0)

    if "description" in df.columns:
        df["description"] = df["description"].astype(str).str.strip()

    return df


def enregistrer(nom, df):
    out = df.copy()
    if "date" in out.columns:
        out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    os.makedirs(DATA_DIR, exist_ok=True)
    out.to_csv(
        chemin(nom),
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        quoting=csv.QUOTE_MINIMAL,
    )
    charger.clear()


def nettoyer_lignes(df):
    df = df.copy()
    if "description" not in df.columns:
        return df
    desc = df["description"]
    valide = (
        desc.notna()
        & desc.astype(str).str.strip().ne("")
        & desc.astype(str).str.strip().ne("nan")
    )
    df = df[valide].copy()
    df["description"] = df["description"].astype(str).str.strip()
    return df


def recalculer_tva(df):
    df = df.copy()
    ttc = pd.to_numeric(df["montant_ttc"], errors="coerce").fillna(0.0)
    taux = pd.to_numeric(df["taux_tva"], errors="coerce").fillna(0.0)
    df["montant_ttc"] = ttc.round(2)
    df["taux_tva"] = taux
    df["montant_ht"] = (ttc / (1 + taux / 100)).round(2)
    df["montant_tva"] = (ttc - df["montant_ht"]).round(2)
    return df


def csv_fr(df):
    out = df.copy()
    if "date" in out.columns:
        out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.strftime("%d/%m/%Y")
    return out.to_csv(
        index=False,
        sep=";",
        decimal=",",
        quoting=csv.QUOTE_MINIMAL,
    ).encode("utf-8-sig")


def _total_par_annee(df):
    if df.empty or "date" not in df.columns:
        return pd.Series(dtype=float)
    d = df.dropna(subset=["date"]).copy()
    if d.empty:
        return pd.Series(dtype=float)
    d["année"] = d["date"].dt.year
    return d.groupby("année")["montant_ttc"].sum()


def bilan_annuel():
    recettes = _total_par_annee(charger("recettes")).rename("Recettes")
    depenses = _total_par_annee(charger("depenses")).rename("Dépenses")
    bilan = pd.concat([recettes, depenses], axis=1).fillna(0.0)
    bilan = bilan.reset_index()
    bilan.columns = ["année", "Recettes", "Dépenses"]
    bilan["Bénéfice"] = bilan["Recettes"] - bilan["Dépenses"]
    return bilan.sort_values("année").reset_index(drop=True)


def theme_sombre():
    return st.session_state.get("theme", "Sombre") == "Sombre"


@st.cache_data(show_spinner=False)
def _logo_bytes(sombre):
    if not os.path.exists("logo.png"):
        return None
    image = Image.open("logo.png").convert("RGBA")
    if sombre and image.getextrema()[3][0] > 0:
        rouge, vert, bleu, alpha = image.split()
        inverse = ImageOps.invert(Image.merge("RGB", (rouge, vert, bleu)))
        image = Image.merge("RGBA", (*inverse.split(), alpha))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def afficher_logo():
    logo = _logo_bytes(theme_sombre())
    if logo:
        st.sidebar.image(logo, use_container_width=True)


def appliquer_theme():
    sombre = theme_sombre()
    fond = "#0d1117" if sombre else "#f6f8fb"
    carte = "#1a2232" if sombre else "#ffffff"
    texte = "#e6e9ef" if sombre else "#1c2433"
    sidebar = "#141b28" if sombre else "#eaf0f7"
    bordure = "rgba(130,145,170,0.28)"
    st.markdown(
        f"""
        <style>
          .stApp {{ background-color: {fond}; color: {texte}; }}
          section[data-testid="stSidebar"] {{ background-color: {sidebar}; }}
          div[data-testid="stMetric"] {{
              background-color: {carte};
              border: 1px solid {bordure};
              border-radius: 16px;
              padding: 18px 20px 10px 20px;
          }}
          div[data-testid="stMetric"] label p, div[data-testid="stMetric"] div p {{
              color: {texte} !important;
          }}
          h1, h2, h3, h4 {{ color: {texte}; }}
          .stMarkdown p, .stMarkdown li {{ color: {texte}; }}
          div[data-testid="stDataFrame"] {{ border-radius: 12px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def euro(valeur):
    return f"{valeur:,.2f}".replace(",", " ").replace(".", ",") + " €"
