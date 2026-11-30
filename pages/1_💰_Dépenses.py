import os

import pandas as pd
import streamlit as st

from utils import afficher_logo, COLONNES, appliquer_theme, charger, enregistrer, euro, fichiers_presents, nettoyer_lignes, recalculer_tva

st.set_page_config(page_title="Dépenses", page_icon="💰", layout="wide")
appliquer_theme()
afficher_logo()

st.title("💰 Dépenses")

df = charger("depenses").copy()
if df.empty:
    if not os.path.exists("data/depenses.csv"):
        presents = ", ".join(f"`{d}/{f}`" for d, f in fichiers_presents()) or "aucun"
        st.warning(
            "Aucune dépense trouvée. Placez votre fichier sous le nom **data/depenses.csv** "
            f"(fichiers actuellement détectés : {presents})."
        )
    df = pd.DataFrame(columns=COLONNES)

edited = st.data_editor(
    df,
    column_config={
        "date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
        "description": st.column_config.TextColumn("Description", width="large"),
        "montant_ttc": st.column_config.NumberColumn("Montant TTC", format="%.2f €"),
        "taux_tva": st.column_config.NumberColumn("Taux TVA (%)", format="%.1f"),
        "montant_ht": st.column_config.NumberColumn("Montant HT", format="%.2f €"),
        "montant_tva": st.column_config.NumberColumn("TVA", format="%.2f €"),
    },
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    key="editeur_depenses",
)

total = float(pd.to_numeric(edited["montant_ttc"], errors="coerce").fillna(0.0).sum())
st.markdown(f"**Total dépenses TTC : {euro(total)}**")

if st.button("💾 Enregistrer", type="primary"):
    out = recalculer_tva(nettoyer_lignes(edited)).sort_values("date")
    enregistrer("depenses", out)
    st.success("Dépenses enregistrées.")
    st.rerun()
