-- ==========================================================
-- TRANSFORMATION LOGIC: FROM RAW → CLEAN TABLE
-- ==========================================================

CREATE OR REPLACE TABLE YOUTUBE_TRENDING AS
SELECT
    RAW:id::string AS video_id,
    RAW:snippet:title::string AS title,
    RAW:snippet:channelTitle::string AS channel_title,
    RAW:snippet:publishedAt::timestamp_ntz AS published_at,
    RAW:snippet:categoryId::string AS category_id,
    RAW:statistics:viewCount::int AS view_count,
    RAW:statistics:likeCount::int AS like_count,
    RAW:statistics:commentCount::int AS comment_count,
    RAW:contentDetails:duration::string AS duration,
    RAW:contentDetails:definition::string AS definition,
    RAW:snippet:tags AS tags,
    RAW:snippet:description::string AS description
FROM YOUTUBE_RAW
WHERE RAW:id IS NOT NULL;
