import datetime

import pandas as pd
import streamlit as st

from utils import appliquer_theme, charger, enregistrer, euro, lire_parametres

st.set_page_config(page_title="Factures", page_icon="🧾", layout="wide")
appliquer_theme()

st.title("🧾 Factures")

params = lire_parametres()
recettes = charger("recettes")

with st.form("nouvelle_facture", border=True):
    st.markdown("**Nouvelle facture**")
    c1, c2 = st.columns(2)
    date_facture = c1.date_input("Date de la facture", value=datetime.date.today())
    montant = c2.number_input("Montant TTC (€)", min_value=0.0, format="%.2f")
    c3, c4 = st.columns(2)
    client = c3.text_input("Client")
    objet = c4.text_input("Objet")
    taux = st.number_input(
        "Taux de TVA (%)",
        min_value=0.0,
        max_value=100.0,
        value=float(params["taux_tva_defaut"]),
        format="%.1f",
        disabled=not params["assujetti_tva"],
    )
    creee = st.form_submit_button("➕ Créer la facture", type="primary")

if creee:
    if not client.strip() or montant <= 0:
        st.error("Renseignez le client et un montant supérieur à 0.")
    else:
        existantes = recettes[
            recettes["description"].astype(str).str.contains("Facture n°", na=False)
        ]
        numero = f"{date_facture.year}-{len(existantes) + 1:04d}"
        ht = round(montant / (1 + taux / 100), 2)
        ligne = {
            "date": pd.Timestamp(date_facture),
            "description": f"Facture n°{numero} {client.strip()} — {objet.strip()}".rstrip(" —"),
            "montant_ttc": montant,
            "taux_tva": taux,
            "montant_ht": ht,
            "montant_tva": round(montant - ht, 2),
        }
        recettes = pd.concat([recettes, pd.DataFrame([ligne])], ignore_index=True)
        recettes = recettes.sort_values("date").reset_index(drop=True)
        enregistrer("recettes", recettes)
        st.success(f"Facture n°{numero} enregistrée dans les recettes.")
        st.rerun()

st.subheader("Factures enregistrées")

factures = recettes[
    recettes["description"].astype(str).str.contains("Facture n°", na=False)
].copy()

if factures.empty:
    st.info("Aucune facture enregistrée pour le moment.")
    st.stop()

annees = ["Toutes"] + sorted(factures["date"].dropna().dt.year.unique().astype(int).tolist())
filtre = st.selectbox("Filtrer par année", annees, key="filtre_factures")

if filtre != "Toutes":
    factures = factures[factures["date"].dt.year == filtre]

st.dataframe(
    factures,
    column_config={
        "date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
        "description": st.column_config.TextColumn("Facture", width="large"),
        "montant_ttc": st.column_config.NumberColumn("Montant TTC", format="%.2f €"),
        "taux_tva": st.column_config.NumberColumn("Taux TVA (%)", format="%.1f"),
        "montant_ht": st.column_config.NumberColumn("Montant HT", format="%.2f €"),
        "montant_tva": st.column_config.NumberColumn("TVA", format="%.2f €"),
    },
    use_container_width=True,
    hide_index=True,
)

total = float(factures["montant_ttc"].fillna(0.0).sum())
st.markdown(f"**Total facturé TTC : {euro(total)}**")
