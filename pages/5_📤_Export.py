import io

import pandas as pd
import streamlit as st
from pandas import ExcelWriter

from utils import afficher_logo, appliquer_theme, bilan_annuel, charger, csv_fr

st.set_page_config(page_title="Export", page_icon="📤", layout="wide")
appliquer_theme()
afficher_logo()

st.title("📤 Export")

depenses = charger("depenses")
recettes = charger("recettes")
previsions = charger("previsions")
bilan = bilan_annuel()

st.subheader("📄 Export CSV (compatible Excel français)")

if not depenses.empty:
    st.download_button(
        label="⬇️ Télécharger les dépenses (CSV)",
        data=csv_fr(depenses),
        file_name="depenses.csv",
        mime="text/csv",
    )

if not recettes.empty:
    st.download_button(
        label="⬇️ Télécharger les recettes (CSV)",
        data=csv_fr(recettes),
        file_name="recettes.csv",
        mime="text/csv",
    )

if not previsions.empty:
    st.download_button(
        label="⬇️ Télécharger les prévisions (CSV)",
        data=csv_fr(previsions),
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

st.markdown("---")
st.subheader("📊 Export Excel multi-onglets")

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
    for feuille in writer.sheets.values():
        feuille.autofit()

st.download_button(
    label="⬇️ Télécharger le fichier Excel (tout)",
    data=buffer.getvalue(),
    file_name="Comptabilite_Sculpteur.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.info(
    "Les CSV utilisent le point-virgule, la virgule décimale et l'encodage UTF-8 avec BOM : "
    "ils s'ouvrent directement dans Excel en français, sans manipulation."
)
