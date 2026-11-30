import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import appliquer_theme, bilan_annuel, charger, euro, fichiers_presents, theme_sombre

st.set_page_config(
    page_title="Comptabilité Sculpteur",
    page_icon="🎨",
    layout="wide",
)

appliquer_theme()

if os.path.exists("logo.png"):
    from PIL import Image

    st.sidebar.image(Image.open("logo.png"), use_container_width=True)

st.sidebar.radio("Thème", ["Sombre", "Clair"], key="theme", horizontal=True)
st.sidebar.caption("Philip Hanquet — Sculpteur")

st.title("🎨 Comptabilité Sculpteur")

recettes = charger("recettes")
depenses = charger("depenses")
bilan = bilan_annuel()

if bilan.empty:
    st.warning(
        "Aucune donnée trouvée. L'application lit les fichiers "
        "**data/depenses.csv**, **data/recettes.csv** et **data/previsions.csv** "
        "(ou tout fichier CSV du dossier contenant ces noms)."
    )
    presents = fichiers_presents()
    if presents:
        st.markdown("**Fichiers détectés :**")
        for dossier, nom in presents:
            st.markdown(f"- `{os.path.join(dossier, nom)}`")
    else:
        st.markdown("Aucun fichier CSV détecté dans le dossier `data/`.")
    st.stop()

annees = ["Toutes"] + sorted(bilan["année"].astype(int).unique().tolist())
filtre = st.selectbox("Filtrer par année", annees)


def par_annee(df):
    if df.empty or filtre == "Toutes":
        return df
    return df[df["date"].dt.year == filtre]


recettes_f = par_annee(recettes)
depenses_f = par_annee(depenses)
tot_rec = float(recettes_f["montant_ttc"].sum()) if not recettes_f.empty else 0.0
tot_dep = float(depenses_f["montant_ttc"].sum()) if not depenses_f.empty else 0.0
benefice = tot_rec - tot_dep
tva = (
    (float(recettes_f["montant_tva"].sum()) if not recettes_f.empty else 0.0)
    - (float(depenses_f["montant_tva"].sum()) if not depenses_f.empty else 0.0)
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Recettes TTC", euro(tot_rec))
c2.metric("Dépenses TTC", euro(tot_dep))
c3.metric("Bénéfice", euro(benefice))
c4.metric("TVA (collectée − déductible)", euro(tva))

sombre = theme_sombre()
template = "plotly_dark" if sombre else "plotly_white"
vert = "#2ecc71"
rouge = "#e0605c"
bleu = "#4da3ff"

st.subheader("Évolution mensuelle")


def par_mois(df):
    if df.empty:
        return pd.Series(dtype=float)
    d = df.dropna(subset=["date"]).copy()
    if d.empty:
        return pd.Series(dtype=float)
    d["mois"] = d["date"].dt.to_period("M").dt.to_timestamp()
    return d.groupby("mois")["montant_ttc"].sum()


m_rec = par_mois(recettes_f)
m_dep = par_mois(depenses_f)
fig = go.Figure()
fig.add_bar(x=m_rec.index, y=m_rec.values, name="Recettes", marker_color=vert)
fig.add_bar(x=m_dep.index, y=m_dep.values, name="Dépenses", marker_color=rouge)
fig.update_layout(
    barmode="group",
    template=template,
    height=330,
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(orientation="h", y=1.12),
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Bilan annuel")
fig2 = go.Figure()
fig2.add_bar(x=bilan["année"], y=bilan["Recettes"], name="Recettes", marker_color=vert)
fig2.add_bar(x=bilan["année"], y=bilan["Dépenses"], name="Dépenses", marker_color=rouge)
fig2.add_scatter(
    x=bilan["année"],
    y=bilan["Bénéfice"],
    name="Bénéfice",
    mode="lines+markers",
    line=dict(color=bleu, width=3),
)
fig2.update_layout(
    barmode="group",
    template=template,
    height=330,
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(orientation="h", y=1.12),
)
st.plotly_chart(fig2, use_container_width=True)

st.dataframe(
    bilan,
    column_config={
        "année": st.column_config.NumberColumn("Année", format="%d"),
        "Recettes": st.column_config.NumberColumn("Recettes", format="%.2f €"),
        "Dépenses": st.column_config.NumberColumn("Dépenses", format="%.2f €"),
        "Bénéfice": st.column_config.NumberColumn("Bénéfice", format="%.2f €"),
    },
    use_container_width=True,
    hide_index=True,
)
