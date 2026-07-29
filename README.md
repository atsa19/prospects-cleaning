# Prospects Cleaning

Exercice pratique — nettoyage d'un fichier CSV de prospects.

## Contexte
Nettoyage et fiabilisation d'un fichier CSV de prospects avant intégration CRM.

## Livrables
- `analyse_anomalies.md` — analyse des anomalies identifiées et hypothèses de traitement
- `clean_prospects.py` — script Python de nettoyage commenté
- `prospects_clean.csv` — fichier nettoyé produit par le script
- `anomalies_report.csv` — rapport des anomalies nécessitant une vérification humaine

## Structure des branches
- `feature/analyse` — analyse des anomalies
- `feature/nettoyage` — script de nettoyage
- `feature/rapport` — génération du rapport d'anomalies

## Choix techniques
- Les données manquantes ne sont pas supprimées — elles sont signalées
- Les montants aberrants ne sont pas corrigés — ils sont signalés pour validation humaine
- La déduplication se fait après normalisation des emails en minuscules