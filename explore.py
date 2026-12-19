import pandas as pd

tables = [
    "movies_metadata_parquet",
    "ratings_small_parquet",
    "genres_parquet",
    "credits_parquet",
    "keywords_parquet",
    "bad_movies",
]

for t in tables:
    print("\n====================")
    print("TABLE:", t)

    try:
        df = pd.read_parquet(t)

        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("Column names:", df.columns.tolist())
        print("Missing values:", df.isna().sum().sum())
        print("Duplicates:", df.duplicated().sum())

    except Exception as e:
        print("ERROR:", e)
        