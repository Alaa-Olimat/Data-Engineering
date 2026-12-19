# Movies Data Engineering Pipeline (Track D)

## Team Roles & Responsibilities
* **Person 1 (Data Ingestion, Storage & Cleaning):** Setting up storage zones (`raw`, `clean`, `curated`), data ingestion, data quality validation, and Parquet conversion.
* **Person 2 (Modeling, Workflow & Analytics):** Designing the Star Schema data model (`build_curated.py`, `glue_modeling_job.py`), writing analytical SQL queries (`queries.sql`), building the visual analytics dashboard (`run_analytics.py`, `dashboard.png`), and pipeline documentation.

---

## Analytical Questions
1. **Top Revenue Genres:** Which movie genres generate the highest total revenue?
2. **Highest-Rated Movies:** What are the top 10 highest-rated movies (with at least 500 votes)?
3. **Production & Budget Trends:** How have the number of produced movies and their average budgets changed over the years?
4. **Language Distribution & Profitability:** What are the most common original languages, and what is the average revenue for each language?
5. **Return on Investment (ROI):** What is the relationship between a movie's budget and its box office revenue?

---

## Data Modeling (Star Schema)
```mermaid
erDiagram
    fact_movie_performance ||--o{ dim_movies : "movie_id_num"
    fact_movie_performance ||--o{ dim_date : "date_key"
    fact_movie_performance ||--o{ movie_genres : "movie_id_num"
    movie_genres }o--|| dim_genres : "genre_id"
    fact_ratings ||--o{ dim_movies : "movieId = movie_id_num"
    dim_movies ||--o| dim_credits : "id"
    dim_movies ||--o| dim_keywords : "id"
```

---

## Project Files (Analytics & Modeling)
* `build_curated.py`: Builds the Star Schema tables (`fact_movie_performance`, `fact_ratings`, `dim_movies`, `dim_genres`, `movie_genres`, `dim_date`, `dim_credits`, `dim_keywords`).
* `glue_modeling_job.py`: AWS Glue PySpark reference script for automated cloud transformation into the curated zone (local execution verified via `build_curated.py` and `run_analytics.py`).
* `queries.sql`: Five analytical SQL queries answering the business questions.
* `run_analytics.py`: Executes the SQL queries using DuckDB and generates the visual dashboard.

---

## Analytics Dashboard
![Analytics Dashboard](dashboard.png)