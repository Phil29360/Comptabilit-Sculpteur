import pandas as pd
import streamlit as st

from utils import afficher_logo, COLONNES_PREVISIONS, appliquer_theme, charger, enregistrer, euro, nettoyer_lignes, recalculer_tva

st.set_page_config(page_title="Prévisions", page_icon="🔮", layout="wide")
appliquer_theme()
afficher_logo()

st.title("🔮 Prévisions")

df = charger("previsions").copy()
if df.empty:
    df = pd.DataFrame(columns=COLONNES_PREVISIONS)
if "type" not in df.columns:
    df["type"] = "Dépense"

edited = st.data_editor(
    df,
    column_config={
        "date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
        "description": st.column_config.TextColumn("Description", width="large"),
        "type": st.column_config.SelectboxColumn(
            "Type",
            options=["Recette", "Dépense"],
            default="Dépense",
            width="small",
        ),
        "montant_ttc": st.column_config.NumberColumn("Montant TTC", format="%.2f €"),
        "taux_tva": st.column_config.NumberColumn("Taux TVA (%)", format="%.1f"),
        "montant_ht": st.column_config.NumberColumn("Montant HT", format="%.2f €"),
        "montant_tva": st.column_config.NumberColumn("TVA", format="%.2f €"),
    },
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    key="editeur_previsions",
)

prev_rec = float(
    edited.loc[edited["type"] == "Recette", "montant_ttc"].fillna(0.0).sum()
) if "type" in edited.columns else 0.0
prev_dep = float(
    edited.loc[edited["type"] == "Dépense", "montant_ttc"].fillna(0.0).sum()
) if "type" in edited.columns else 0.0

c1, c2, c3 = st.columns(3)
c1.metric("Prévisions recettes", euro(prev_rec))
c2.metric("Prévisions dépenses", euro(prev_dep))
c3.metric("Prévisions bénéfice", euro(prev_rec - prev_dep))

if st.button("💾 Enregistrer", type="primary"):
    out = recalculer_tva(nettoyer_lignes(edited)).sort_values("date")
    if "type" not in out.columns:
        out["type"] = "Dépense"
    out["type"] = out["type"].fillna("Dépense").where(out["type"].isin(["Recette", "Dépense"]), "Dépense")
    enregistrer("previsions", out)
    st.success("Prévisions enregistrées.")
    st.rerun()

st.markdown("---")
st.subheader("Prévu vs réalisé")


def total_par_annee(frame):
    if frame.empty:
        return pd.Series(dtype=float)
    d = frame.dropna(subset=["date"]).copy()
    if d.empty:
        return pd.Series(dtype=float)
    d["année"] = d["date"].dt.year
    return d.groupby("année")["montant_ttc"].sum()


prev = edited
rec_realise = total_par_annee(charger("recettes"))
dep_realise = total_par_annee(charger("depenses"))

if "type" in prev.columns and not prev.empty:
    prev_r = total_par_annee(prev[prev["type"] == "Recette"]).rename("Prévu recettes")
    prev_d = total_par_annee(prev[prev["type"] == "Dépense"]).rename("Prévu dépenses")
    comparaison = pd.concat(
        [prev_r, rec_realise.rename("Réalisé recettes"), prev_d, dep_realise.rename("Réalisé dépenses")],
        axis=1,
    ).fillna(0.0).reset_index()
    comparaison.columns = ["année", "Prévu recettes", "Réalisé recettes", "Prévu dépenses", "Réalisé dépenses"]
    comparaison["Écart recettes"] = comparaison["Réalisé recettes"] - comparaison["Prévu recettes"]
    comparaison["Écart dépenses"] = comparaison["Réalisé dépenses"] - comparaison["Prévu dépenses"]
    st.dataframe(
        comparaison,
        column_config={
            "année": st.column_config.NumberColumn("Année", format="%d"),
            "Prévu recettes": st.column_config.NumberColumn(format="%.2f €"),
            "Réalisé recettes": st.column_config.NumberColumn(format="%.2f €"),
            "Prévu dépenses": st.column_config.NumberColumn(format="%.2f €"),
            "Réalisé dépenses": st.column_config.NumberColumn(format="%.2f €"),
            "Écart recettes": st.column_config.NumberColumn(format="%.2f €"),
            "Écart dépenses": st.column_config.NumberColumn(format="%.2f €"),
        },
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Ajoutez des prévisions pour comparer avec le réalisé.")
