# Movie Data Engineering Pipeline (PySpark)

Phase 1 deliverables: ingestion, cleaning, 8-rule quality checks, bad-record isolation, and Parquet export.

## Summary Metrics
- **Movies after deduplication:** 45,436
- **Clean movies (`movies_metadata_parquet`):** 45,335
- **Isolated bad movies (`bad_movies`):** 101 (90 date issues, 11 language issues, 6 revenue issues, 3 ID issues, 3 budget issues; rows may have multiple issues)
- **Ratings (`ratings_small_parquet`):** 100,004 (0 invalid rating ranges)
- **Null `movie_id_num` / Negative budget or revenue:** 0

## Deliverables Note
Raw CSV/ZIP files and `clean_deliverables.zip` are excluded via `.gitignore` and shared separately with the teammate.
