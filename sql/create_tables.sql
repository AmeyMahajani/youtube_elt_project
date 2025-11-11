-- ==========================================================
-- CREATE RAW STAGING TABLE (stores raw JSON files from S3)
-- ==========================================================

CREATE OR REPLACE TABLE youtube_raw (
    raw VARIANT
);

-- ==========================================================
-- CREATE CLEAN TABLE (flattened and ready for Power BI)
-- ==========================================================

CREATE OR REPLACE TABLE youtube_trending AS
SELECT
    raw:id::string AS video_id,
    raw:snippet:title::string AS title,
    raw:snippet:channelTitle::string AS channel_title,
    raw:snippet:publishedAt::timestamp_ntz AS published_at,
    raw:snippet:categoryId::string AS category_id,
    raw:statistics:viewCount::int AS view_count,
    raw:statistics:likeCount::int AS like_count,
    raw:statistics:commentCount::int AS comment_count,
    raw:contentDetails:duration::string AS duration,
    raw:contentDetails:definition::string AS definition
FROM youtube_raw
WHERE raw:id IS NOT NULL;
