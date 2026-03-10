import pandas as pd
import polars as pl
import os
import time
from datetime import datetime

# ============================================================
# CONFIGURATION
# ============================================================

# ⚠️ Chemin vers le fichier CSV — adaptez si nécessaire
CSV_PATH = r"C:\Users\user\Desktop\S1\Architecture Data\tp_netflix\netflix.csv"

# Dossier de sortie (créé automatiquement s'il n'existe pas)
os.makedirs("output", exist_ok=True)

CURRENT_YEAR = datetime.now().year


# ============================================================
# PARTIE 2 — ÉTAPE 1 : EXPLORATION
# ============================================================

print("\n" + "=" * 60)
print("   ÉTAPE 1 : EXPLORATION INITIALE")
print("=" * 60)

df = pd.read_csv(CSV_PATH)

print("\n--- 5 premières lignes ---")
print(df.head())

print(f"\n--- Dimensions ---")
print(f"Lignes : {df.shape[0]}   |   Colonnes : {df.shape[1]}")

print("\n--- Types de colonnes ---")
print(df.dtypes)

print("\n--- Valeurs manquantes par colonne ---")
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
missing_df = pd.DataFrame({"Manquants": missing, "Pourcentage (%)": missing_pct})
print(missing_df[missing_df["Manquants"] > 0])


# ============================================================
# PARTIE 2 — ÉTAPE 2 : NETTOYAGE
# ============================================================

print("\n" + "=" * 60)
print("   ÉTAPE 2 : NETTOYAGE")
print("=" * 60)

# Supprimer les lignes entièrement vides
before = len(df)
df.dropna(how="all", inplace=True)
print(f"Lignes entièrement vides supprimées : {before - len(df)}")

# Gérer les valeurs manquantes spécifiques
df["director"].fillna("Unknown", inplace=True)
df["cast"].fillna("Not specified", inplace=True)
df["country"].fillna("Unknown", inplace=True)
print("Valeurs manquantes remplies : director / cast / country")

# Supprimer les doublons
before = len(df)
df.drop_duplicates(inplace=True)
print(f"Doublons supprimés : {before - len(df)}")

# Standardiser les textes
df["type"] = df["type"].str.upper().str.strip()

text_cols = ["title", "director", "cast", "country",
             "rating", "listed_in", "description"]
for col in text_cols:
    df[col] = df[col].str.strip()

print("Standardisation texte effectuée (majuscules + strip)")


# ============================================================
# PARTIE 2 — ÉTAPE 3 : FEATURE ENGINEERING
# ============================================================

print("\n" + "=" * 60)
print("   ÉTAPE 3 : FEATURE ENGINEERING")
print("=" * 60)

# release_age
df["release_age"] = CURRENT_YEAR - df["release_year"]

# is_recent
df["is_recent"] = (df["release_year"] >= 2018).astype(int)

# content_length_category
def categorize_length(row):
    try:
        if row["type"] == "MOVIE":
            minutes = int(str(row["duration"]).replace(" min", "").strip())
            if minutes < 60:
                return "Short"
            elif minutes <= 120:
                return "Medium"
            else:
                return "Long"
        else:  # TV SHOW
            seasons = int(str(row["duration"]).split(" ")[0].strip())
            if seasons < 2:
                return "Short"
            elif seasons <= 4:
                return "Medium"
            else:
                return "Long"
    except:
        return "Unknown"

df["content_length_category"] = df.apply(categorize_length, axis=1)

print("Nouvelles colonnes créées :")
print(f"  → release_age           : exemple {df['release_age'].iloc[0]}")
print(f"  → is_recent             : exemple {df['is_recent'].iloc[0]}")
print(f"  → content_length_category : exemple {df['content_length_category'].iloc[0]}")


# ============================================================
# PARTIE 3 — ANALYSE MÉTIER
# ============================================================

print("\n" + "=" * 60)
print("   PARTIE 3 : ANALYSE MÉTIER")
print("=" * 60)

# 1. Nombre de films et séries
type_counts = df["type"].value_counts()
print("\n1. Répartition Films / Séries :")
for t, count in type_counts.items():
    print(f"   {t} : {count:,}")

# 2. Top 5 pays producteurs
print("\n2. Top 5 des pays producteurs :")
top_countries = (
    df["country"]
    .str.split(", ")
    .explode()
    .str.strip()
    .value_counts()
    .head(5)
)
for i, (country, count) in enumerate(top_countries.items(), 1):
    print(f"   {i}. {country} : {count:,} œuvres")

# 3. Contenus par année de sortie
print("\n3. Nombre de contenus par année de sortie (10 dernières années) :")
by_year = df["release_year"].value_counts().sort_index(ascending=False).head(10)
for year, count in by_year.items():
    bar = "█" * (count // 50)
    print(f"   {year} : {count:>4}  {bar}")

# 4. Durée moyenne des films
movies_df = df[df["type"] == "MOVIE"].copy()
movies_df["duration_min"] = pd.to_numeric(
    movies_df["duration"].str.replace(" min", "").str.strip(),
    errors="coerce"
)
avg_duration = movies_df["duration_min"].mean()
print(f"\n4. Durée moyenne des films : {avg_duration:.1f} minutes")

# 5. Pourcentage de contenus récents
pct_recent = df["is_recent"].mean() * 100
print(f"\n5. Contenus récents (≥ 2018) : {pct_recent:.1f}%")


# ============================================================
# PARTIE 4 — EXPORT PARQUET
# ============================================================

print("\n" + "=" * 60)
print("   PARTIE 4 : EXPORT PROFESSIONNEL")
print("=" * 60)

output_path = "output/netflix_clean.parquet"
df.to_parquet(output_path, index=False, compression="snappy")
print(f"Fichier exporté : {output_path}")
print(f"Taille du DataFrame final : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")


# ============================================================
# PARTIE 5 — BONUS : POLARS vs PANDAS (comparaison temps)
# ============================================================

print("\n" + "=" * 60)
print("   PARTIE 5 : BONUS — PERFORMANCE PANDAS vs POLARS")
print("=" * 60)

# --- PANDAS ---
start_pandas = time.time()

df_pd = pd.read_csv(CSV_PATH)
df_pd.dropna(how="all", inplace=True)
df_pd["director"].fillna("Unknown", inplace=True)
df_pd["cast"].fillna("Not specified", inplace=True)
df_pd["country"].fillna("Unknown", inplace=True)
df_pd.drop_duplicates(inplace=True)
df_pd["type"] = df_pd["type"].str.upper().str.strip()
df_pd["release_age"] = CURRENT_YEAR - df_pd["release_year"]
df_pd["is_recent"] = (df_pd["release_year"] >= 2018).astype(int)

end_pandas = time.time()
pandas_time = end_pandas - start_pandas

# --- POLARS ---
start_polars = time.time()

df_pl = pl.read_csv(CSV_PATH, infer_schema_length=10000)
df_pl = df_pl.filter(~pl.all_horizontal(pl.all().is_null()))
df_pl = df_pl.with_columns([
    pl.col("director").fill_null("Unknown"),
    pl.col("cast").fill_null("Not specified"),
    pl.col("country").fill_null("Unknown"),
    pl.col("type").str.to_uppercase().str.strip_chars(),
])
df_pl = df_pl.unique()
df_pl = df_pl.with_columns([
    (CURRENT_YEAR - pl.col("release_year")).alias("release_age"),
    (pl.col("release_year") >= 2018).cast(pl.Int8).alias("is_recent"),
])

end_polars = time.time()
polars_time = end_polars - start_polars

print(f"\n  Pandas  : {pandas_time:.4f} secondes  ({df_pd.shape[0]:,} lignes)")
print(f"  Polars  : {polars_time:.4f} secondes  ({df_pl.shape[0]:,} lignes)")

if polars_time < pandas_time:
    speedup = pandas_time / polars_time
    print(f"\n  ✅ Polars est {speedup:.1f}x plus rapide que Pandas !")
else:
    print(f"\n  ⚠️  Pandas plus rapide sur ce dataset (petit volume).")

print("\n" + "=" * 60)
print("   PIPELINE COMPLET TERMINÉ AVEC SUCCÈS ✅")
print("=" * 60)