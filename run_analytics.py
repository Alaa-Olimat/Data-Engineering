from pathlib import Path
import duckdb
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
CURATED_DIR = BASE_DIR / "curated"
QUERIES_FILE = BASE_DIR / "queries.sql"
OUT_CHART = BASE_DIR / "dashboard.png"

con = duckdb.connect()

tables = [
    "dim_movies",
    "dim_genres",
    "dim_date",
    "dim_credits",
    "dim_keywords",
    "fact_movie_performance",
    "fact_ratings",
    "movie_genres",
]
for t in tables:
    p = CURATED_DIR / f"{t}.parquet"
    if p.exists():
        con.execute(f"CREATE OR REPLACE VIEW {t} AS SELECT * FROM read_parquet('{p.as_posix()}')")

if QUERIES_FILE.exists():
    raw_sql = QUERIES_FILE.read_text(encoding="utf-8")
    statements = [s.strip() for s in raw_sql.split(";") if s.strip()]
    print(f"Found {len(statements)} SQL statements in queries.sql")
    for idx, stmt in enumerate(statements, start=1):
        try:
            df_q = con.execute(stmt).df()
            print(f"\n--- Query {idx} ({len(df_q)} rows) ---")
            print(df_q.head(5))
        except Exception as e:
            print(f"\n--- Query {idx} skipped/error: {e} ---")

top_genres = con.execute("""
    SELECT g.genre_name, COUNT(*) AS movie_count
    FROM movie_genres mg
    JOIN dim_genres g ON mg.genre_id = g.genre_id
    GROUP BY g.genre_name
    ORDER BY movie_count DESC
    LIMIT 10
""").df()

movies_per_year = con.execute("""
    SELECT d.release_year, COUNT(*) AS movies
    FROM fact_movie_performance f
    JOIN dim_date d ON f.date_key = d.date_key
    WHERE d.release_year BETWEEN 1950 AND 2020
    GROUP BY d.release_year
    ORDER BY d.release_year
""").df()

rating_dist = con.execute("""
    SELECT rating, COUNT(*) AS cnt
    FROM fact_ratings
    GROUP BY rating
    ORDER BY rating
""").df()

top_revenue = con.execute("""
    SELECT m.title, f.revenue_num / 1e6 AS revenue_m
    FROM fact_movie_performance f
    JOIN dim_movies m ON f.movie_id_num = m.movie_id_num
    WHERE f.revenue_num IS NOT NULL AND f.revenue_num > 0
    ORDER BY f.revenue_num DESC
    LIMIT 8
""").df()

fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.suptitle("Movies Analytics Dashboard", fontsize=16, fontweight="bold")

if not top_genres.empty:
    axes[0, 0].barh(top_genres["genre_name"][::-1], top_genres["movie_count"][::-1])
    axes[0, 0].set_title("Top 10 Genres")
    axes[0, 0].set_xlabel("Movies")

if not movies_per_year.empty:
    axes[0, 1].plot(movies_per_year["release_year"], movies_per_year["movies"])
    axes[0, 1].set_title("Movies Released per Year (1950-2020)")
    axes[0, 1].set_xlabel("Year")
    axes[0, 1].set_ylabel("Count")

if not rating_dist.empty:
    axes[1, 0].bar(rating_dist["rating"].astype(str), rating_dist["cnt"])
    axes[1, 0].set_title("Ratings Distribution")
    axes[1, 0].set_xlabel("Rating")
    axes[1, 0].set_ylabel("Count")

if not top_revenue.empty:
    axes[1, 1].barh(top_revenue["title"][::-1], top_revenue["revenue_m"][::-1])
    axes[1, 1].set_title("Top Movies by Revenue ($M)")
    axes[1, 1].set_xlabel("Revenue ($ Millions)")

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(OUT_CHART, dpi=150)
print(f"\nSaved dashboard to: {OUT_CHART}")