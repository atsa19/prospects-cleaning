# Analyse des anomalies — prospects.csv

## 1. Doublons

**Anomalie :** Trois contacts apparaissent plusieurs fois dans le fichier.

- **Julien Marchand** (lignes 1 et 3) : même email, même date, même montant. La ligne 3 a un espace parasite dans le prénom et le nom, et le téléphone est vide.
  → Conserver la ligne 1 qui est la plus complète. Supprimer la ligne 3.

- **Thomas Petit** (lignes 7 et 9) : même email, même montant, même date exprimée dans deux formats différents (2025-04-01 et 01/04/2025).
  → Conserver la ligne 7. Supprimer la ligne 9.

- **David Cohen** (lignes 12 et 14) : même email mais casse différente — david.cohen@gmail.com vs DAVID.COHEN@GMAIL.COM. Sans normalisation préalable des emails, ce doublon ne serait pas détecté automatiquement.
  → Normaliser tous les emails en minuscules d'abord, puis dédupliquer. Conserver la ligne 12.

**Pourquoi c'est critique :** un doublon dans un CRM signifie deux emails envoyés à la même personne, deux commerciaux qui contactent le même prospect, et des statistiques faussées.

---

## 2. Formats de dates incohérents

**Anomalie :** Trois formats de dates coexistent dans la colonne `signup_date`.
- Format français : 15/03/2025
- Format ISO : 2025-03-20
- Format texte libre : 22 mars 2025

→ Standardiser toutes les dates au format ISO YYYY-MM-DD. Ce format est universel, triable et compatible avec tous les outils data.

**Pourquoi c'est un problème :** sans format unique, il est impossible de trier ou filtrer les prospects par date d'inscription de façon fiable.

---

## 3. Formats de pays incohérents

**Anomalie :** La colonne `country` contient des valeurs non standardisées.
- FR, fr, France → doivent tous devenir FR
- MA, ma → doivent tous devenir MA
- RO → déjà correct

→ Standardiser en code ISO 2 lettres majuscules. "France" est converti en "FR" manuellement via un dictionnaire de correspondance.

**Pourquoi c'est un problème :** sans format unique, une segmentation "tous les prospects français" retournerait trois groupes séparés au lieu d'un seul.

---

## 4. Emails en majuscules

**Anomalie :** La ligne 14 contient DAVID.COHEN@GMAIL.COM en majuscules.

→ Normaliser tous les emails en minuscules. Les adresses email sont insensibles à la casse — c'est la même adresse.

**Pourquoi c'est un problème :** sans normalisation, HubSpot verrait deux contacts distincts là où il n'y en a qu'un.

---

## 5. Montants aberrants ou manquants

**Anomalie :** Plusieurs problèmes sur la colonne `amount`.

- **Ligne 6 :** montant -150 EUR → valeur négative impossible pour un prospect. Peut être un remboursement ou une erreur de saisie.
- **Ligne 10 :** montant 100 000 EUR → valeur statistiquement très éloignée des autres (800 à 1500 EUR). Peut être un gros client ou une erreur.
- **Lignes 5 et 13 :** montant vide → donnée manquante.

→ Ne pas supprimer ces lignes. Les signaler dans un rapport d'anomalies pour validation humaine. Sur un CRM en production, on ne corrige pas une donnée financière sans confirmation métier.

---

## 6. Prénom manquant

**Anomalie :** Ligne 11 — la colonne `first_name` est vide. Seul le nom de famille "Rousseau" est présent.

→ Laisser vide. On ne peut pas inventer un prénom. Signaler dans le rapport pour complétion manuelle.

---

## 7. Devises incohérentes

**Anomalie :** Des contacts marocains (MA) ont des montants en EUR (ligne 8) ou en MAD (lignes 8 et 13).

→ Ne pas corriger. La règle métier n'est pas claire — un contact marocain peut légitimement payer en EUR ou en MAD selon son contrat. Ce n'est pas une décision technique, c'est une décision business. Signaler dans le rapport.

---

## Récapitulatif des actions

| Anomalie | Action | Automatisable |
|---|---|---|
| Doublons | Dédupliquer après normalisation email | ✅ Oui |
| Formats de dates | Standardiser en YYYY-MM-DD | ✅ Oui |
| Formats de pays | Standardiser en ISO 2 lettres majuscules | ✅ Oui |
| Emails en majuscules | Normaliser en minuscules | ✅ Oui |
| Montant négatif | Signaler dans rapport | ✅ Oui |
| Montant aberrant | Signaler dans rapport | ✅ Oui |
| Montant manquant | Signaler dans rapport | ✅ Oui |
| Prénom manquant | Signaler dans rapport | ✅ Oui |
| Devises incohérentes | Signaler dans rapport | ✅ Oui |