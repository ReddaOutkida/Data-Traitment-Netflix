# TP1 — Prétraitement et Analyse du Catalogue Netflix

## Objectif
Mettre en place un pipeline de Data Engineering complet sur un dataset réel Netflix :
nettoyage, feature engineering, analyse métier et export optimisé.

## Description du Dataset
- **Fichier** : `netflix.csv`
- **Lignes** : ~8 800 œuvres (films + séries)
- **Colonnes** : show_id, type, title, director, cast, country, date_added,
  release_year, rating, duration, listed_in, description

## Étapes du Pipeline

1. **Exploration** — chargement, dimensions, types, valeurs manquantes
2. **Nettoyage** — suppression doublons, remplissage NaN, standardisation texte
3. **Feature Engineering** — release_age, is_recent, content_length_category
4. **Analyse Métier** — répartition, top pays, durée moyenne, contenus récents
5. **Export** — format Parquet compressé (Snappy)
6. **Bonus** — comparaison performance Pandas vs Polars

## Résultats Clés
- Films (MOVIE) : ~6 100  |  Séries (TV SHOW) : ~2 700
- Top pays : United States, India, United Kingdom, Japan, South Korea
- Durée moyenne des films : ~99 minutes
- Contenus récents (≥ 2018) : ~60%

## Instructions d'Exécution

### 1. Créer l'environnement
```bash
conda create -n tp_netflix python=3.11
conda activate tp_netflix
pip install -r requirements.txt
```

### 2. Adapter le chemin dans pipeline.py
```python
CSV_PATH = r"C:\Users\user\Desktop\S1\Architecture Data\netflix.csv"
```

### 3. Lancer le pipeline
```bash
python pipeline.py
```

### 4. Résultat
Le fichier nettoyé est exporté dans `output/netflix_clean.parquet`
