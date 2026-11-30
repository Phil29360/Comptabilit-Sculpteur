import csv
import os
import random
from datetime import date, timedelta

import pandas as pd

random.seed(42)

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA, exist_ok=True)

LIEUX = ["Nantes", "Pornic", "Châteaubriant", "Saint-Nazaire", "Vannes", "Rennes", "Ancenis"]
CLIENTS = ["Martin Dubois", "Claire Lemoine", "Galerie Arts Raku", "Sophie Marchand", "Julien Perrot", "MJC Centre social", "Galerie Terre & Feu", "Nadine Roussel", "Hôtel Kéranna", "Collectif Céramique 44"]
FOURNISSEURS = ["La Boîte à Terre", "Céramiqu'Store", "Mano-Mano", "Leroy-Merlin", "Air Liquide", "Comptoir des Argiles", "Techno-Fer"]

DEPENSES_MODELES = [
    "Terre chamottée 25 kg — {f}",
    "Émaux raku (assortiment) — {f}",
    "Engobes et pigments — {f}",
    "Bouteille de gaz propane — {f}",
    "Outillage modelage — {f}",
    "Résine et vernis de finition — {f}",
    "Fours et résistances (réparation) — {f}",
    "Stand salon des artisans — {v}",
    "Inscription exposition — Galerie {v}",
    "Transport œuvres (aller-retour {v})",
    "Assurance professionnelle annuelle",
    "Cotisation chambre de métiers",
    "Hébergement site web",
    "Documentation photo des œuvres",
    "Emballages et cartons d'expédition",
]

RECETTES_MODELES = [
    "Vente galerie — Galerie Arts Raku ({v})",
    "Vente galerie — Galerie Terre & Feu ({v})",
    "Marché des créateurs ({v})",
    "Atelier initiation raku — {c}",
    "Vente directe atelier — {c}",
    "Commande sculpture sur mesure — {c}",
    "Exposition collective ({v})",
    "Location d'œuvre — {c}",
]


def montant_depense(libelle):
    if "gaz" in libelle.lower():
        return round(random.uniform(28, 95), 2)
    if "stand" in libelle.lower() or "exposition" in libelle.lower():
        return round(random.uniform(120, 460), 2)
    if "assurance" in libelle.lower():
        return round(random.uniform(85, 120), 2)
    if "chambre de métiers" in libelle.lower():
        return round(random.uniform(79, 190), 2)
    if "site web" in libelle.lower():
        return random.choice([3.6, 7.2])
    return round(random.uniform(12, 140), 2)


def montant_recette(libelle):
    if "Marché" in libelle:
        return round(random.uniform(80, 380), 2)
    if "Atelier" in libelle:
        return round(random.uniform(150, 620), 2)
    if "Commande" in libelle:
        return round(random.uniform(200, 1150), 2)
    if "Location" in libelle:
        return round(random.uniform(40, 160), 2)
    return round(random.uniform(35, 420), 2)


def generer_lignes(modeles, nb, type_montant, annees):
    lignes = []
    debut = date.today() - timedelta(days=365 * 4)
    for _ in range(nb):
        modele = random.choice(modeles)
        libelle = modele.format(
            f=random.choice(FOURNISSEURS),
            v=random.choice(LIEUX),
            c=random.choice(CLIENTS),
        )
        annee = random.choice(annees)
        try:
            d = date(annee, random.randint(1, 12), random.randint(1, 28))
        except ValueError:
            d = date(annee, 6, 15)
        if d < debut:
            d = date(debut.year, d.month, min(d.day, 28))
        montant = type_montant(libelle)
        taux = random.choice([0.0, 0.0, 0.0, 20.0])
        lignes.append(
            {
                "date": d.strftime("%Y-%m-%d"),
                "description": libelle,
                "montant_ttc": montant,
                "taux_tva": taux,
                "montant_ht": round(montant / (1 + taux / 100), 2),
                "montant_tva": round(montant - montant / (1 + taux / 100), 2),
            }
        )
    return lignes


def generer_previsions(nb):
    previsions_modeles = [
        ("Recette", "Commande sculpture — {c}"),
        ("Recette", "Exposition personnelle — Galerie {v}"),
        ("Recette", "Ateliers raku (série de 6 séances) — {c}"),
        ("Recette", "Vente galerie — Galerie Arts Raku"),
        ("Dépense", "Achat four additionnel"),
        ("Dépense", "Stand salon céramique — {v}"),
        ("Dépense", "Renouvellement stock émaux — {f}"),
        ("Dépense", "Communication (site + flyers)"),
    ]
    lignes = []
    annee_courante = date.today().year
    for _ in range(nb):
        type_p, modele = random.choice(previsions_modeles)
        libelle = modele.format(
            c=random.choice(CLIENTS),
            v=random.choice(LIEUX),
            f=random.choice(FOURNISSEURS),
        )
        montant = round(random.uniform(80, 900), 2)
        lignes.append(
            {
                "date": date(annee_courante + random.randint(0, 1), random.randint(1, 12), random.randint(1, 28)).strftime("%Y-%m-%d"),
                "description": libelle,
                "type": type_p,
                "montant_ttc": montant,
                "taux_tva": 0.0,
                "montant_ht": montant,
                "montant_tva": 0.0,
            }
        )
    return lignes


def ecrire(nom, lignes, colonnes):
    df = pd.DataFrame(lignes, columns=colonnes).sort_values("date")
    df.to_csv(
        os.path.join(DATA, f"{nom}.csv"),
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        quoting=csv.QUOTE_MINIMAL,
    )
    print(f"{nom}.csv : {len(df)} lignes")


annees = [date.today().year - i for i in range(5)]
ecrire("depenses", generer_lignes(DEPENSES_MODELES, 70, montant_depense, annees), ["date", "description", "montant_ttc", "taux_tva", "montant_ht", "montant_tva"])
ecrire("recettes", generer_lignes(RECETTES_MODELES, 55, montant_recette, annees), ["date", "description", "montant_ttc", "taux_tva", "montant_ht", "montant_tva"])
ecrire("previsions", generer_previsions(12), ["date", "description", "type", "montant_ttc", "taux_tva", "montant_ht", "montant_tva"])
