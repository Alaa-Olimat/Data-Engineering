import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, StructType, StructField, IntegerType, StringType

args = getResolvedOptions(sys.argv, ["JOB_NAME", "S3_BUCKET"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

bucket = args["S3_BUCKET"]
clean_path = f"s3://{bucket}/clean"
curated_path = f"s3://{bucket}/curated"

# 1. Read cleaned Parquet tables from S3
movies = spark.read.parquet(f"{clean_path}/movies_metadata_parquet")
ratings = spark.read.parquet(f"{clean_path}/ratings_small_parquet")
genres = spark.read.parquet(f"{clean_path}/genres_parquet")
credits = spark.read.parquet(f"{clean_path}/credits_parquet").dropDuplicates(["id"])
keywords = spark.read.parquet(f"{clean_path}/keywords_parquet").dropDuplicates()

# 2. Dimension: dim_movies
dim_movies = movies.select(
    "movie_id_num", "id", "title", "original_title",
    "original_language", "runtime", "status", "adult", "belongs_to_collection"
).dropDuplicates(["movie_id_num"])
dim_movies.write.mode("overwrite").parquet(f"{curated_path}/dim_movies")

# 3. Dimension: dim_genres & Bridge: movie_genres
dim_genres = genres.dropDuplicates(["genre_id"])
dim_genres.write.mode("overwrite").parquet(f"{curated_path}/dim_genres")

genre_schema = ArrayType(StructType([
    StructField("id", IntegerType(), True),
    StructField("name", StringType(), True)
]))
movie_genres = movies.select(
    "movie_id_num",
    F.explode(F.from_json(F.col("genres"), genre_schema)).alias("g")
).select("movie_id_num", F.col("g.id").alias("genre_id")).dropDuplicates()
movie_genres.write.mode("overwrite").parquet(f"{curated_path}/movie_genres")

# 4. Dimension: dim_date
dim_date = movies.select(F.to_date("release_date_parsed").alias("release_date")).dropna().distinct()
dim_date = dim_date.select(
    F.date_format("release_date", "yyyyMMdd").cast("int").alias("date_key"),
    "release_date",
    F.year("release_date").alias("release_year"),
    F.month("release_date").alias("release_month"),
    F.quarter("release_date").alias("release_quarter")
)
dim_date.write.mode("overwrite").parquet(f"{curated_path}/dim_date")

# 5. Dimension: dim_credits & dim_keywords
credits.write.mode("overwrite").parquet(f"{curated_path}/dim_credits")
keywords.write.mode("overwrite").parquet(f"{curated_path}/dim_keywords")

# 6. Fact: fact_movie_performance
fact_movies = movies.select(
    "movie_id_num", "release_date_parsed", "budget_num", "revenue_num",
    "profit_estimate", "vote_average", "vote_count", "popularity",
    F.date_format(F.to_date("release_date_parsed"), "yyyyMMdd").cast("int").alias("date_key")
)
fact_movies.write.mode("overwrite").parquet(f"{curated_path}/fact_movie_performance")

# 7. Fact: fact_ratings
ratings.write.mode("overwrite").parquet(f"{curated_path}/fact_ratings")

job.commit()