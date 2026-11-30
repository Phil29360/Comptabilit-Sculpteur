import io
import os
import zipfile
from datetime import date

import pandas as pd
import streamlit as st

from utils import afficher_logo, appliquer_theme, chemin, enregistrer, lire_parametres

st.set_page_config(page_title="Sauvegardes", page_icon="💾", layout="wide")
appliquer_theme()
afficher_logo()

st.title("💾 Sauvegardes")

st.subheader("Créer une sauvegarde")

buffer = io.BytesIO()
with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
    for nom in ("depenses", "recettes", "previsions", "parametres"):
        fichier = os.path.join("data", f"{nom}.{'csv' if nom != 'parametres' else 'json'}")
        if os.path.exists(fichier):
            archive.write(fichier, os.path.basename(fichier))

st.download_button(
    label="⬇️ Télécharger la sauvegarde complète (zip)",
    data=buffer.getvalue(),
    file_name=f"sauvegarde_comptabilite_{date.today().strftime('%Y%m%d')}.zip",
    mime="application/zip",
)

st.markdown("---")
st.subheader("Restaurer des données")

fichier = st.file_uploader("Fichier CSV (dépenses, recettes ou prévisions)", type="csv")

if fichier is not None:
    cible = st.selectbox(
        "Enregistrer sous",
        ("depenses", "recettes", "previsions"),
        format_func=lambda n: n.capitalize(),
    )
    try:
        df = pd.read_csv(fichier, sep=None, engine="python")
    except Exception as e:
        st.error(f"Lecture impossible : {e}")
        st.stop()

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)

    st.dataframe(df.head(10), use_container_width=True, hide_index=True)

    colonnes_requises = {"date", "description", "montant_ttc"}
    if cible == "previsions":
        colonnes_requises.add("type")

    if not colonnes_requises.issubset(df.columns):
        st.error(f"Colonnes manquantes : {', '.join(sorted(colonnes_requises - set(df.columns)))}")
    else:
        if st.button("🔁 Remplacer les données actuelles", type="primary"):
            enregistrer(cible, df)
            st.success(f"{cible}.csv remplacé ({len(df)} lignes).")
            st.rerun()
