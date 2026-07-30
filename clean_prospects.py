
import pandas as pd

# Chargement du fichier source
# On ne modifie jamais la source — on travaille sur une copie
df = pd.read_csv("prospects.csv", dtype={"phone": str})
# Après le chargement du CSV, ajouter :
df["phone"] = df["phone"].astype(str).str.replace(".0", "", regex=False)
df["phone"] = df["phone"].str.replace("nan", "", regex=False)
print(f"Fichier chargé : {len(df)} lignes")

# ─── TRANSFORMATION 1 : Normalisation des emails ───
# Les emails sont insensibles à la casse.
# Sans normalisation, DAVID.COHEN@GMAIL.COM et david.cohen@gmail.com
# seraient vus comme deux contacts différents — on raterait le doublon.
df["email"] = df["email"].str.lower().str.strip()

print(df["email"])

# ─── TRANSFORMATION 2 : Standardisation des pays ───
# FR, fr, France doivent tous devenir FR
# MA, ma doivent devenir MA
# Sans ça, un filtre "pays = FR" raterait "fr" et "France"
mapping_pays = {
    "france": "FR",
    "fr": "FR",
    "ma": "MA",
    "ro": "RO",
}
df["country"] = df["country"].str.strip().str.lower().map(
    lambda x: mapping_pays.get(x, x.upper()) if isinstance(x, str) else x
)

print(df["country"])

# ─── TRANSFORMATION 3 : Standardisation des dates ───
# Trois formats coexistent : DD/MM/YYYY, YYYY-MM-DD, "22 mars 2025"
# On essaie plusieurs formats successivement pour couvrir tous les cas

# Dictionnaire de traduction des mois français → anglais
# Nécessaire car Python ne reconnaît pas les mois en français nativement
mois_fr = {
    "janvier": "January", "février": "February", "mars": "March",
    "avril": "April", "mai": "May", "juin": "June",
    "juillet": "July", "août": "August", "septembre": "September",
    "octobre": "October", "novembre": "November", "décembre": "December"
}

def traduire_mois_fr(date_str):
    """Traduit les mois français en anglais dans une chaîne de date."""
    if isinstance(date_str, str):
        for mois, traduction in mois_fr.items():
            if mois in date_str.lower():
                return date_str.lower().replace(mois, traduction)
    return date_str

def parser_date(date_str):
    if pd.isna(date_str):
        return None
    # Traduire les mois français avant de parser
    date_str = traduire_mois_fr(date_str)
    formats = [
        "%Y-%m-%d",      # 2025-03-20
        "%d/%m/%Y",      # 15/03/2025
        "%d %B %Y",      # 22 March 2025
        "%d %b %Y",      # 22 Mar 2025
    ]
    for fmt in formats:
        try:
            return pd.to_datetime(date_str, format=fmt).strftime("%Y-%m-%d")
        except:
            continue
    print(f"⚠️  Date non reconnue : {date_str}")
    return None

df["signup_date"] = df["signup_date"].apply(parser_date)

# Vérifier les dates non converties
dates_non_converties = df[df["signup_date"].isna()]
if len(dates_non_converties) > 0:
    print(f"⚠️  {len(dates_non_converties)} date(s) non convertie(s) à vérifier manuellement")
    print(dates_non_converties[["email", "signup_date"]])

print(df["signup_date"])

# ─── TRANSFORMATION 4 : Nettoyage des espaces parasites ───
# La ligne 3 contient " Julien " et " Marchand " avec des espaces
# avant et après. On nettoie toutes les colonnes texte.
colonnes_texte = ["first_name", "last_name", "email", "country", "source"]
for col in colonnes_texte:
    if df[col].dtype == "object":
        df[col] = df[col].str.strip()

print(df[["first_name", "last_name"]].to_string())

# ─── TRANSFORMATION 5 : Déduplication ───
# On déduplique sur l'email — après normalisation en minuscules.
# Stratégie : garder la ligne la plus complète (moins de NaN).
# On trie par nombre de valeurs non-nulles décroissant,
# puis on garde la première occurrence de chaque email.
# Pourquoi pas juste keep="first" ? Parce que la première occurrence
# n'est pas forcément la plus complète — ex: ligne 3 (Julien Marchand)
# n'a pas de téléphone alors que ligne 1 en a un.

nb_lignes_avant = len(df)

df["_completude"] = df.notna().sum(axis=1)
df = df.sort_values("_completude", ascending=False)
df = df.drop_duplicates(subset=["email"], keep="first")
df = df.drop(columns=["_completude"])
df = df.sort_values("id").reset_index(drop=True)

nb_lignes_apres = len(df)
print(f"Doublons supprimés : {nb_lignes_avant - nb_lignes_apres}")
print(f"Lignes restantes : {nb_lignes_apres}")
print(df[["id", "first_name", "last_name", "email"]].to_string())

# ─── TRANSFORMATION 6 : Identification des anomalies ───
# On ne corrige pas ces anomalies — on les signale pour validation humaine.
# Sur un CRM en production, on ne modifie jamais une donnée financière
# ou manquante sans confirmation métier.
anomalies = []

# Montants négatifs
montants_negatifs = df[df["amount"] < 0]
for _, row in montants_negatifs.iterrows():
    anomalies.append({
        "id": row["id"],
        "email": row["email"],
        "type_anomalie": "montant_negatif",
        "valeur": row["amount"],
        "action_recommandee": "Vérifier si remboursement ou erreur de saisie"
    })

# Montants manquants
montants_manquants = df[df["amount"].isna()]
for _, row in montants_manquants.iterrows():
    anomalies.append({
        "id": row["id"],
        "email": row["email"],
        "type_anomalie": "montant_manquant",
        "valeur": None,
        "action_recommandee": "Compléter le montant manuellement"
    })


# Montants aberrants — au delà de 3 ecarts-types de la moyenne
# On exclut les valeurs nulles et négatives pour calculer la moyenne
montants_valides = df["amount"].dropna()
montants_valides = montants_valides[montants_valides > 0]
if len(montants_valides) > 0:
    mediane = montants_valides.median()
    # On utilise la médiane car plus robuste que la moyenne
    # sur un petit dataset avec des valeurs très dispersées
    # Seuil : 5x la médiane — choix arbitraire à ajuster avec l'équipe
    seuil = mediane * 5
    montants_aberrants = df[df["amount"] > seuil]
    for _, row in montants_aberrants.iterrows():
        anomalies.append({
            "id": row["id"],
            "email": row["email"],
            "type_anomalie": "montant_aberrant",
            "valeur": row["amount"],
            "action_recommandee": f"Vérifier — dépasse le seuil de {seuil:.0f} EUR (5x la médiane)"
        })

# Prénoms manquants
prenoms_manquants = df[df["first_name"].isna() | (df["first_name"] == "")]
for _, row in prenoms_manquants.iterrows():
    anomalies.append({
        "id": row["id"],
        "email": row["email"],
        "type_anomalie": "prenom_manquant",
        "valeur": None,
        "action_recommandee": "Compléter le prénom manuellement"
    })

# Devises à vérifier — contact MA avec EUR
contacts_ma_eur = df[(df["country"] == "MA") & (df["currency"] == "EUR")]
for _, row in contacts_ma_eur.iterrows():
    anomalies.append({
        "id": row["id"],
        "email": row["email"],
        "type_anomalie": "devise_a_verifier",
        "valeur": row["currency"],
        "action_recommandee": "Vérifier si paiement en EUR est correct pour ce contact marocain"
    })

print(f"\n{len(anomalies)} anomalie(s) identifiée(s) pour validation humaine")
for a in anomalies:
    print(f"  → [{a['type_anomalie']}] {a['email']} — {a['action_recommandee']}")

df["amount"] = df["amount"].astype("Int64")


# ─── TRANSFORMATION 7 : Sauvegarde des fichiers de sortie ───
# prospects_clean.csv → fichier nettoyé, prêt pour import CRM
# anomalies_report.csv → rapport des anomalies à vérifier humainement
# On ne supprime pas les lignes avec anomalies — elles sont dans
# les deux fichiers. C'est à l'équipe de décider quoi faire.

df.to_csv("prospects_clean.csv", index=False)
print(f"\n✅ Fichier nettoyé sauvegardé : prospects_clean.csv ({len(df)} lignes)")

if anomalies:
    df_anomalies = pd.DataFrame(anomalies)
    df_anomalies.to_csv("anomalies_report.csv", index=False)
    print(f"✅ Rapport d'anomalies sauvegardé : anomalies_report.csv ({len(anomalies)} anomalies)")

print(f"\n── Résumé ──────────────────────────────")
print(f"Lignes initiales     : 14")
print(f"Doublons supprimés   : 3")
print(f"Lignes finales       : {len(df)}")
print(f"Anomalies à vérifier : {len(anomalies)}")
print(f"────────────────────────────────────────")