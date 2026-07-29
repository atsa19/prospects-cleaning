
import pandas as pd

# Chargement du fichier source
# On ne modifie jamais la source — on travaille sur une copie
df = pd.read_csv("prospects.csv")
print(f"Fichier chargé : {len(df)} lignes")

# ─── TRANSFORMATION 1 : Normalisation des emails ───
# Les emails sont insensibles à la casse.
# Sans normalisation, DAVID.COHEN@GMAIL.COM et david.cohen@gmail.com
# seraient vus comme deux contacts différents — on raterait le doublon.
df["email"] = df["email"].str.lower().str.strip()

print(df["email"])