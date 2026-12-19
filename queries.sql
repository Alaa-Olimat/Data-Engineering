-- 1. Top Revenue Genres (requires a movie-to-genre bridge/mapping table)
-- Note: dim_genres contains the 19 genre lookup rows; map movies to genres before summing revenue.
SELECT
    g.genre_name,
    SUM(f.revenue_num) AS total_revenue
FROM fact_movie_performance f
JOIN movie_genres mg ON f.movie_id_num = mg.movie_id_num
JOIN dim_genres g ON mg.genre_id = g.genre_id
GROUP BY g.genre_name
ORDER BY total_revenue DESC
LIMIT 10;

-- 2. Top 10 Highest-Rated Movies (minimum vote_count threshold)
SELECT
    m.title,
    f.vote_average,
    f.vote_count
FROM fact_movie_performance f
JOIN dim_movies m ON f.movie_id_num = m.movie_id_num
WHERE f.vote_count >= 500
ORDER BY f.vote_average DESC, f.vote_count DESC
LIMIT 10;

-- 3. Production & Budget Trends by Year
SELECT
    d.release_year,
    COUNT(f.movie_id_num) AS movie_count,
    AVG(f.budget_num) AS avg_budget
FROM fact_movie_performance f
JOIN dim_date d ON f.date_key = d.date_key
WHERE d.release_year IS NOT NULL
GROUP BY d.release_year
ORDER BY d.release_year DESC;

-- 4. Language Distribution & Profitability
SELECT
    m.original_language,
    COUNT(f.movie_id_num) AS movie_count,
    AVG(f.revenue_num) AS avg_revenue
FROM fact_movie_performance f
JOIN dim_movies m ON f.movie_id_num = m.movie_id_num
GROUP BY m.original_language
ORDER BY movie_count DESC
LIMIT 10;

-- 5. Return on Investment (ROI) / Budget vs Revenue
SELECT
    COUNT(*) AS valid_movies,
    CORR(budget_num, revenue_num) AS budget_revenue_corr,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY (revenue_num - budget_num) / NULLIF(budget_num, 0)) AS median_roi
FROM fact_movie_performance
WHERE budget_num > 0 AND revenue_num >= 0;