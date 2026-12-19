import ast
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "curated"
OUT_DIR.mkdir(exist_ok=True)

# 1. Load cleaned Parquet datasets
movies = pd.read_parquet(BASE_DIR / "movies_metadata_parquet")
ratings = pd.read_parquet(BASE_DIR / "ratings_small_parquet")
genres = pd.read_parquet(BASE_DIR / "genres_parquet")
credits = pd.read_parquet(BASE_DIR / "credits_parquet").drop_duplicates(subset=["id"])
keywords = pd.read_parquet(BASE_DIR / "keywords_parquet").drop_duplicates()

# 2. Dimension: dim_movies
dim_movies_cols = [
    c
    for c in [
        "movie_id_num",
        "id",
        "title",
        "original_title",
        "original_language",
        "runtime",
        "status",
        "adult",
        "belongs_to_collection",
    ]
    if c in movies.columns
]
dim_movies = movies[dim_movies_cols].drop_duplicates(subset=["movie_id_num"]).copy()
dim_movies.to_parquet(OUT_DIR / "dim_movies.parquet", index=False)

# 3. Dimension: dim_genres & Bridge: movie_genres
dim_genres = genres.drop_duplicates(subset=["genre_id"]).copy()
dim_genres.to_parquet(OUT_DIR / "dim_genres.parquet", index=False)

def parse_genres(val):
    try:
        return [int(g["id"]) for g in ast.literal_eval(str(val)) if "id" in g]
    except Exception:
        return []

mg_rows = []
for row in movies[["movie_id_num", "genres"]].dropna().itertuples():
    for gid in parse_genres(row.genres):
        mg_rows.append({"movie_id_num": row.movie_id_num, "genre_id": gid})

movie_genres = pd.DataFrame(mg_rows).drop_duplicates()
if not movie_genres.empty and "genre_id" in movie_genres.columns:
    movie_genres["genre_id"] = pd.to_numeric(movie_genres["genre_id"], errors="coerce").astype("Int64")
movie_genres.to_parquet(OUT_DIR / "movie_genres.parquet", index=False)

# 4. Dimension: dim_date
dates = pd.to_datetime(movies["release_date_parsed"], errors="coerce")
dim_date = pd.DataFrame({"release_date": dates.dropna().unique()}).sort_values("release_date")
dim_date["date_key"] = dim_date["release_date"].dt.strftime("%Y%m%d").astype(int)
dim_date["release_year"] = dim_date["release_date"].dt.year
dim_date["release_month"] = dim_date["release_date"].dt.month
dim_date["release_quarter"] = dim_date["release_date"].dt.quarter
dim_date = dim_date[["date_key", "release_date", "release_year", "release_month", "release_quarter"]]
dim_date.to_parquet(OUT_DIR / "dim_date.parquet", index=False)

# 5. Dimension: dim_credits & dim_keywords
dim_credits = credits.copy()
dim_credits.to_parquet(OUT_DIR / "dim_credits.parquet", index=False)

dim_keywords = keywords.copy()
dim_keywords.to_parquet(OUT_DIR / "dim_keywords.parquet", index=False)

# 6. Fact: fact_movie_performance
fact_cols = [
    c
    for c in [
        "movie_id_num",
        "release_date_parsed",
        "budget_num",
        "revenue_num",
        "profit_estimate",
        "vote_average",
        "vote_count",
        "popularity",
    ]
    if c in movies.columns
]
fact_movies = movies[fact_cols].copy()
fact_movies["date_key"] = pd.to_datetime(
    fact_movies["release_date_parsed"], errors="coerce"
).dt.strftime("%Y%m%d")
fact_movies["date_key"] = pd.to_numeric(fact_movies["date_key"], errors="coerce").astype("Int64")
fact_movies.to_parquet(OUT_DIR / "fact_movie_performance.parquet", index=False)

# 7. Fact: fact_ratings
ratings.to_parquet(OUT_DIR / "fact_ratings.parquet", index=False)

print("Curated tables generated in:", OUT_DIR)
for p in sorted(OUT_DIR.glob("*.parquet")):
    df = pd.read_parquet(p)
    print(f"- {p.name}: {len(df)} rows, {len(df.columns)} cols")