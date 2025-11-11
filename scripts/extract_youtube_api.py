"""
Extract trending YouTube video data and save as raw JSON.
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import json
import datetime
from pathlib import Path
from googleapiclient.discovery import build
from config.config import YOUTUBE_API_KEY  # ✅ fixed import

def fetch_youtube_data(region="US", max_results=50):
    """
    Fetch trending videos from YouTube Data API (mostPopular list)
    """
    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    all_items = []
    next_page_token = None

    while True:
        request = youtube.videos().list(
            part="id,snippet,statistics,contentDetails",
            chart="mostPopular",
            regionCode=region,
            maxResults=min(max_results, 50),
            pageToken=next_page_token
        )
        response = request.execute()
        all_items.extend(response.get("items", []))
        next_page_token = response.get("nextPageToken")

        # Stop after 200 videos to limit quota use
        if not next_page_token or len(all_items) >= 200:
            break

    return all_items


def save_raw_data(items, output_dir="data"):
    """
    Save YouTube trending data to JSON file under /data
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"raw_youtube_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    print(f"✅ Saved {len(items)} records to {filepath}")
    return filepath


if __name__ == "__main__":
    print("Fetching trending YouTube videos...")
    items = fetch_youtube_data(region="US", max_results=100)
    save_raw_data(items)
