# Comptabilité Sculpteur

Application de comptabilité pour artiste sculpteur : tableau de bord visuel,
dépenses, recettes, prévisions, factures, sauvegardes et exports
(compatibles Excel français).

## Première installation

1. Installer Python depuis [python.org/downloads](https://www.python.org/downloads/)
   (cocher « Add python.exe to PATH » pendant l'installation).
2. Dans le dossier de l'application, ouvrir PowerShell et lancer :

```powershell
python -m pip install -r requirements.txt
```

## Lancer l'application

Double-cliquer sur `lancer_comptabilite.bat`, ou dans un terminal :

```powershell
python -m streamlit run Comptabilite_Sculpteur.py
```

## Raccourci sur le bureau (avec le logo)

Double-cliquer sur `creer_raccourci_bureau.bat` : un raccourci
« Comptabilite Sculpteur » avec l'icône du logo est créé sur le bureau.

## Données

- L'application lit les fichiers `data/depenses.csv`, `data/recettes.csv`
  et `data/previsions.csv` (ou tout fichier CSV du dossier contenant ces noms).
- Le bilan annuel est recalculé automatiquement à partir des dépenses et
  recettes : pas besoin de fichier séparé.
- Sauvegarde complète : page « 💾 Sauvegardes » de l'application.

## Informations de facturation

Renseigner nom, adresse, SIRET, email et téléphone dans la page
« ⚙️ Paramètres » : ils apparaissent sur les factures imprimables
(page « 🧾 Factures », avec le logo).
