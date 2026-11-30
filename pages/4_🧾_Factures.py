import base64
import datetime
import os
import re

import pandas as pd
import streamlit as st

from utils import afficher_logo, appliquer_theme, charger, enregistrer, euro, lire_parametres

st.set_page_config(page_title="Factures", page_icon="🧾", layout="wide")
appliquer_theme()
afficher_logo()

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

factures_toutes = recettes[
    recettes["description"].astype(str).str.contains("Facture n°", na=False)
].copy()
factures = factures_toutes.copy()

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

st.markdown("---")
st.subheader("🖨️ Aperçu imprimable")


def logo_base64():
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")
    return None


def bloc_vendeur(infos):
    nom = infos.get("nom") or "Philip Hanquet"
    lignes = [nom]
    if infos.get("activite"):
        lignes.append(infos["activite"])
    if infos.get("adresse"):
        lignes.extend(infos["adresse"].splitlines())
    if infos.get("siret"):
        lignes.append(f"SIRET : {infos['siret']}")
    if infos.get("email"):
        lignes.append(infos["email"])
    if infos.get("telephone"):
        lignes.append(infos["telephone"])
    return "<br/>".join(lignes)


def facture_html(ligne, infos):
    description = str(ligne["description"])
    correspondance = re.search(r"Facture n°\s*(\S+)", description)
    numero = correspondance.group(1) if correspondance else ""
    reste = re.sub(r"Facture n°\s*\S+\s*", "", description).strip()
    if " — " in reste:
        client, objet = reste.split(" — ", 1)
    else:
        client, objet = reste, ""

    date_fr = pd.to_datetime(ligne["date"]).strftime("%d/%m/%Y")
    ttc = float(ligne["montant_ttc"])
    taux = float(ligne["taux_tva"])
    ht = float(ligne["montant_ht"])
    tva = float(ligne["montant_tva"])

    logo = logo_base64()
    logo_html = (
        f'<img src="data:image/png;base64,{logo}" alt="logo" style="max-width:280px; max-height:140px;"/>'
        if logo
        else ""
    )

    style_cellule = "text-align:right; padding:8px 12px;"
    lignes_totaux = ""
    if taux > 0:
        lignes_totaux = (
            f"<tr><td></td><td style=\"{style_cellule}\">Total HT</td><td style=\"{style_cellule}\">{ht:.2f} €</td></tr>"
            f"<tr><td></td><td style=\"{style_cellule}\">TVA ({taux:.1f} %)</td><td style=\"{style_cellule}\">{tva:.2f} €</td></tr>"
        )
    lignes_totaux += (
        f"<tr style=\"font-weight:700; border-top:2px solid #1c2433;\"><td></td>"
        f"<td style=\"{style_cellule}\">Total TTC</td><td style=\"{style_cellule}\">{ttc:.2f} €</td></tr>"
    )

    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif; color:#1c2433; background:#ffffff;
                border:1px solid #d7dde8; border-radius:12px; padding:32px 40px; max-width:800px;">
      <div style="display:flex; justify-content:space-between; align-items:flex-start;">
        <div>{logo_html}</div>
        <div style="text-align:right;">
          <div style="font-size:26px; font-weight:700; letter-spacing:2px;">FACTURE</div>
          <div style="color:#5a6b85;">n° {numero}</div>
          <div style="color:#5a6b85;">Date : {date_fr}</div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; margin-top:28px; font-size:14px;">
        <div>
          <div style="font-weight:700; margin-bottom:6px;">Émetteur</div>
          <div style="line-height:1.5;">{bloc_vendeur(infos)}</div>
        </div>
        <div style="text-align:right;">
          <div style="font-weight:700; margin-bottom:6px;">Client</div>
          <div style="line-height:1.5;">{client or '—'}</div>
        </div>
      </div>
      <table style="width:100%; border-collapse:collapse; margin-top:28px; font-size:14px;">
        <tr style="background:#eef2f8;">
          <th style="text-align:left; padding:10px 12px;">Prestation</th>
          <th style="text-align:right; padding:10px 12px; width:180px;">Montant</th>
        </tr>
        <tr>
          <td style="padding:12px; border-bottom:1px solid #e5eaf2;">{objet or 'Prestation sculpteur'}</td>
          <td style="padding:12px; border-bottom:1px solid #e5eaf2; text-align:right;">{ht:.2f} €</td>
        </tr>
        {lignes_totaux}
      </table>
      <div style="margin-top:24px; font-size:12px; color:#5a6b85;">
        Merci de votre confiance. Paiement par virement ou chèque.
      </div>
    </div>
    """


choix = st.selectbox(
    "Facture à afficher",
    factures["description"].tolist(),
    index=len(factures) - 1,
)
ligne_choisie = factures[factures["description"] == choix].iloc[0]
apercu = facture_html(ligne_choisie, params)
st.markdown(apercu, unsafe_allow_html=True)

correspondance = re.search(r"Facture n°\s*(\S+)", str(ligne_choisie["description"]))
numero_fichier = correspondance.group(1) if correspondance else "facture"
st.download_button(
    label="⬇️ Télécharger la facture (HTML imprimable)",
    data=apercu,
    file_name=f"facture_{numero_fichier}.html",
    mime="text/html",
)
st.caption("💡 Ouvrez le fichier téléchargé dans votre navigateur, puis Ctrl+P pour l'imprimer ou l'enregistrer en PDF.")

st.markdown("---")
st.subheader("🗑️ Supprimer une facture")

with st.form("supprimer_facture", border=True):
    choix_suppr = st.selectbox("Facture à supprimer", factures_toutes["description"].tolist())
    supprimer = st.form_submit_button("🗑️ Supprimer cette facture")

if supprimer:
    a_jour = recettes[recettes["description"].astype(str) != choix_suppr]
    enregistrer("recettes", a_jour)
    st.success(f"Facture supprimée : {choix_suppr}")
    st.rerun()

st.caption(
    "💡 Le numéro de la prochaine facture est recalculé automatiquement : "
    "si tu supprimes toutes les factures, le compteur repart de n°0001. "
    "Si tu supprimes une facture parmi d'autres, les numéros existants ne sont pas renumérotés — "
    "tu peux ajuster un numéro en modifiant la description dans la page Recettes."
)
