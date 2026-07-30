# Prospects Cleaning

Exercice pratique — nettoyage et fiabilisation d'un fichier CSV de prospects
avant intégration CRM.

---

## Contexte

Tristan m'a fourni un fichier CSV de 14 prospects à nettoyer.
L'objectif : identifier les anomalies, les traiter quand c'est possible
automatiquement, et signaler pour validation humaine ce qui ne peut pas
être corrigé sans confirmation métier.

---

## Livrables

- `analyse_anomalies.md` — analyse des anomalies identifiées et hypothèses
- `clean_prospects.py` — script Python de nettoyage commenté
- `prospects_clean.csv` — fichier nettoyé (11 lignes)
- `anomalies_report.csv` — rapport des 6 anomalies à vérifier humainement

---

## Ma démarche

### Étape 1 — Analyser avant de toucher quoi que ce soit

Avant d'écrire une seule ligne de code, j'ai lu le fichier et listé
toutes les anomalies dans `analyse_anomalies.md`. Pour chaque anomalie
j'ai décidé si elle était automatisable ou si elle nécessitait une
validation humaine.

C'est le même réflexe que j'appliquerai sur HubSpot — cartographier
l'existant et identifier les dépendances avant de modifier quoi que
ce soit en production.

### Étape 2 — Traiter dans le bon ordre

J'ai appliqué les transformations dans un ordre précis et réfléchi :

1. **Normalisation des emails en minuscules** — en premier, avant tout
   le reste. Sans ça, `DAVID.COHEN@GMAIL.COM` et `david.cohen@gmail.com`
   seraient vus comme deux contacts différents et le doublon ne serait
   jamais détecté.

2. **Standardisation des pays** — FR, fr, France → FR via un dictionnaire
   de correspondance.

3. **Standardisation des dates** — trois formats coexistaient.
   J'ai utilisé une fonction avec plusieurs formats successifs.

4. **Nettoyage des espaces parasites** — espaces avant/après dans les
   colonnes texte.

5. **Déduplication** — après normalisation des emails. Stratégie :
   garder la ligne la plus complète (moins de NaN) plutôt que la première
   occurrence.

6. **Identification des anomalies** — montants négatifs, manquants,
   aberrants, prénoms manquants, devises à vérifier.

7. **Sauvegarde** — fichier nettoyé + rapport d'anomalies.

---

## Problèmes rencontrés et résolus avec Claude

### Problème 1 — Les dates en français

En utilisant `pd.to_datetime` avec `dayfirst=True`, 5 dates sur 14
n'étaient pas converties. Claude m'a proposé une fonction `parser_date`
qui essaie plusieurs formats successivement. Mais "22 mars 2025" ne
passait toujours pas — Claude m'a expliqué que Python ne reconnaît pas
les mois en français nativement. Il m'a proposé d'ajouter un dictionnaire
de traduction `mois_fr` qui convertit les mois français en anglais avant
le parsing. Après correction : 14/14 dates converties.

Ce que j'en retiens : toujours tester avec des données réelles — les
cas limites comme les langues ne se voient qu'à l'exécution.

### Problème 2 — La détection des montants aberrants

J'ai utilisé la méthode classique des 3 écarts-types. Le seuil calculé
était de 118 369 EUR — le montant de 100 000 EUR n'était donc pas détecté.
Claude m'a expliqué pourquoi : sur un petit dataset avec des valeurs très
dispersées, l'écart-type est trop grand pour être utile. Il m'a proposé
d'utiliser la médiane × 5 comme seuil — plus robuste sur de petits volumes.
Avec cette méthode, le seuil est à 5 375 EUR et 100 000 EUR est bien
détecté comme aberrant.

Ce que j'en retiens : les méthodes statistiques classiques ne fonctionnent
pas toujours sur de petits datasets. Il faut adapter l'approche au contexte.

### Problème 3 — Les numéros de téléphone perdaient le + et ajoutaient .0

En vérifiant le fichier de sortie `prospects_clean.csv`, j'ai remarqué
que `+33612345678` était devenu `33612345678.0`. Deux causes :
- pandas lit automatiquement la colonne phone comme numérique quand elle
  contient des valeurs manquantes — le `+` est interprété comme un signe
  mathématique et `.0` est ajouté.

Claude m'a expliqué la solution : forcer la lecture de la colonne phone
en texte dès le chargement avec `dtype={"phone": str}`. Les cellules
vides devenant "nan" en texte, j'ai ajouté un `.str.replace("nan", "")`
pour les nettoyer.

Ce que j'en retiens : toujours vérifier le fichier de sortie, pas
seulement la console. Les erreurs de format ne se voient qu'en lisant
le résultat final.

### Problème 4 — Les montants avaient un .0 inutile

Même cause que le téléphone — pandas convertit les colonnes numériques
avec valeurs manquantes en float, ce qui ajoute `.0` sur tous les entiers.
`1200` devenait `1200.0`.

Claude m'a proposé d'utiliser `pd.Int64Dtype()` — un type entier nullable
de pandas qui supporte les valeurs manquantes sans convertir en float.
Une ligne avant la sauvegarde suffit : `df["amount"] = df["amount"].astype("Int64")`.

Ce que j'en retiens : pandas gère les valeurs manquantes en forçant
le type float par défaut. Il faut explicitement spécifier le type
souhaité quand on veut préserver le format entier.

---

## Ce que j'ai choisi de ne pas corriger automatiquement

Certaines anomalies ont été signalées dans `anomalies_report.csv` sans
être corrigées :

- **Montant négatif (-150 EUR)** → peut être un remboursement légitime
  ou une erreur de saisie. Impossible de trancher sans contexte métier.
- **Montants manquants** → on ne peut pas inventer une valeur financière.
- **Montant aberrant (100 000 EUR)** → peut être un gros client légitime.
- **Prénom manquant** → on ne peut pas inventer un prénom.
- **Devise à vérifier** → un contact marocain peut légitimement payer
  en EUR ou en MAD selon son contrat. Ce n'est pas une décision technique.

**Principe appliqué : sur un système en production, on ne supprime et on
ne corrige jamais une donnée sans validation humaine préalable.**

C'est le même principe que j'appliquerai sur HubSpot avec Tristan —
je propose, on valide ensemble, on applique de manière contrôlée.

---

## Structure des branches Git

```
main
├── feature/analyse     → analyse_anomalies.md
└── feature/nettoyage   → clean_prospects.py, prospects_clean.csv,
                          anomalies_report.csv
```

---

## Résumé

| | Valeur |
|---|---|
| Lignes initiales | 14 |
| Doublons supprimés | 3 |
| Lignes finales | 11 |
| Anomalies à vérifier | 6 |