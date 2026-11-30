import streamlit as st

from utils import afficher_logo, appliquer_theme, charger, ecrire_parametres, enregistrer, lire_parametres

st.set_page_config(page_title="Paramètres", page_icon="⚙️", layout="wide")
appliquer_theme()
afficher_logo()

st.title("⚙️ Paramètres")

params = lire_parametres()

st.subheader("TVA")
assujetti = st.toggle("Je suis assujetti à la TVA", value=bool(params["assujetti_tva"]))
taux_defaut = st.number_input(
    "Taux de TVA par défaut (%)",
    min_value=0.0,
    max_value=100.0,
    value=float(params["taux_tva_defaut"]),
    format="%.1f",
    disabled=not assujetti,
)

if st.button("💾 Enregistrer les paramètres"):
    ecrire_parametres(
        {
            "assujetti_tva": bool(assujetti),
            "taux_tva_defaut": float(taux_defaut),
        }
    )
    st.success("Paramètres enregistrés.")

st.markdown("---")
st.subheader("🧾 Informations de facturation")
st.caption("Ces informations apparaissent sur tes factures, à côté du logo.")

with st.form("infos_facturation", border=True):
    nom = st.text_input("Nom / raison sociale", value=str(params.get("nom", "")))
    activite = st.text_input("Activité", value=str(params.get("activite", "Sculpteur")))
    adresse = st.text_area("Adresse", value=str(params.get("adresse", "")))
    siret = st.text_input("SIRET", value=str(params.get("siret", "")))
    email = st.text_input("Email", value=str(params.get("email", "")))
    telephone = st.text_input("Téléphone", value=str(params.get("telephone", "")))
    if st.form_submit_button("💾 Enregistrer les informations"):
        p = lire_parametres()
        p.update(
            {
                "nom": nom.strip(),
                "activite": activite.strip(),
                "adresse": adresse.strip(),
                "siret": siret.strip(),
                "email": email.strip(),
                "telephone": telephone.strip(),
            }
        )
        ecrire_parametres(p)
        st.success("Informations de facturation enregistrées.")

st.markdown("---")
st.subheader("🧹 Maintenance — doublons")

for nom in ("depenses", "recettes", "previsions"):
    df = charger(nom)
    if df.empty:
        continue
    doublons = df[df.duplicated(subset=["date", "description", "montant_ttc"], keep="first")]
    if doublons.empty:
        st.success(f"{nom} : aucun doublon")
    else:
        st.warning(f"{nom} : {len(doublons)} doublon(s) détecté(s)")
        st.dataframe(doublons, use_container_width=True, hide_index=True)
        if st.button(f"Supprimer les doublons de {nom}", key=f"nettoyer_{nom}"):
            enregistrer(nom, df.drop_duplicates(subset=["date", "description", "montant_ttc"], keep="first"))
            st.success(f"Doublons de {nom} supprimés.")
            st.rerun()
