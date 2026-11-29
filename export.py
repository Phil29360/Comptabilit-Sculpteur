import csv
import io
import os

import pandas as pd
import streamlit as st
from PIL import Image
from pandas import ExcelWriter

st.set_page_config(
    page_title="Export Excel structuré",
    layout="centered",
)

st.title("📤 Export Excel structuré")

if os.path.exists("logo.png"):
    logo = Image.open("logo.png")
    st.sidebar.image(logo, use_container_width=True)


# -----------------------------
# Chargement des données
# -----------------------------

def charger_csv(fichier):
    try:
        df = pd.read_csv(fichier)

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")

        if "montant_ttc" in df.columns:
            df["montant_ttc"] = pd.to_numeric(df["montant_ttc"], errors="coerce")

        if "description" in df.columns:
            df["description"] = df["description"].astype(str).str.strip()

        if "date" in df.columns:
            df["année"] = df["date"].dt.year

        return df

    except FileNotFoundError:
        st.warning(f"Fichier introuvable : {fichier}")
        return pd.DataFrame()

    except Exception as e:
        st.error(f"Erreur lecture {fichier} : {e}")
        return pd.DataFrame()


depenses = charger_csv("depenses.csv")
recettes = charger_csv("recettes.csv")
previsions = charger_csv("previsions.csv")


# -----------------------------
# Bilan annuel
# -----------------------------

def bilan_annuel(depenses, recettes):
    total_dep = (
        depenses
        .groupby("année")["montant_ttc"]
        .sum()
        .reset_index(name="Dépenses")
    )

    total_rec = (
        recettes
        .groupby("année")["montant_ttc"]
        .sum()
        .reset_index(name="Recettes")
    )

    bilan = pd.merge(
        total_rec,
        total_dep,
        on="année",
        how="outer",
    ).fillna(0)

    bilan["Bénéfice"] = bilan["Recettes"] - bilan["Dépenses"]

    return bilan.sort_values("année")


if depenses.empty and recettes.empty:
    st.warning("Aucune donnée : depenses.csv et recettes.csv sont introuvables ou vides.")
    bilan = pd.DataFrame()
else:
    bilan = bilan_annuel(depenses, recettes)


# -----------------------------
# Affichage
# -----------------------------

st.subheader("📊 Bilan annuel")

if not bilan.empty:
    st.dataframe(bilan, use_container_width=True)


# -----------------------------
# Export CSV (compatible Excel français)
# -----------------------------

def csv_fr(df):
    return df.to_csv(
        index=False,
        sep=";",
        decimal=",",
        date_format="%d/%m/%Y",
        quoting=csv.QUOTE_MINIMAL,
    ).encode("utf-8-sig")


st.markdown("---")
st.subheader("📄 Export CSV")

if not depenses.empty:
    st.download_button(
        label="⬇️ Télécharger les dépenses (CSV)",
        data=csv_fr(depenses.drop(columns=["année"], errors="ignore")),
        file_name="depenses.csv",
        mime="text/csv",
    )

if not recettes.empty:
    st.download_button(
        label="⬇️ Télécharger les recettes (CSV)",
        data=csv_fr(recettes.drop(columns=["année"], errors="ignore")),
        file_name="recettes.csv",
        mime="text/csv",
    )

if not previsions.empty:
    st.download_button(
        label="⬇️ Télécharger les prévisions (CSV)",
        data=csv_fr(previsions.drop(columns=["année"], errors="ignore")),
        file_name="previsions.csv",
        mime="text/csv",
    )

if not bilan.empty:
    st.download_button(
        label="⬇️ Télécharger le bilan annuel (CSV)",
        data=csv_fr(bilan),
        file_name="bilan_annuel.csv",
        mime="text/csv",
    )


# -----------------------------
# Export Excel multi-onglets
# -----------------------------

buffer = io.BytesIO()

with ExcelWriter(
    buffer,
    engine="xlsxwriter",
    datetime_format="DD/MM/YYYY",
    date_format="DD/MM/YYYY",
) as writer:
    depenses.to_excel(writer, sheet_name="Dépenses", index=False)
    recettes.to_excel(writer, sheet_name="Recettes", index=False)
    previsions.to_excel(writer, sheet_name="Prévisions", index=False)
    bilan.to_excel(writer, sheet_name="Bilan annuel", index=False)

    for sheet in writer.sheets.values():
        sheet.autofit()


st.markdown("---")

st.download_button(
    label="⬇️ Télécharger le fichier Excel",
    data=buffer.getvalue(),
    file_name="Comptabilite_Artiste.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
