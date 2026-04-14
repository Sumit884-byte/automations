import csv
import os
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
from datetime import datetime

# Replace this with your YouTube Data API key
API_KEY = "YOUR_YOUTUBE_API_KEY"

def search_youtube_videos(keyword, max_results=10):
    youtube = build("youtube", "v3", developerKey=API_KEY)
    search_response = youtube.search().list(
        q=keyword,
        part="id,snippet",
        maxResults=max_results,
        type="video"
    ).execute()

    videos = []
    for item in search_response.get("items", []):
        video_id = item["id"]["videoId"]
        title = item["snippet"]["title"]
        channel = item["snippet"]["channelTitle"]
        publish_date = item["snippet"]["publishedAt"]
        videos.append({
            "video_id": video_id,
            "title": title,
            "channel": channel,
            "publish_date": publish_date
        })
    return videos


def get_video_details(video_id):
    youtube = build("youtube", "v3", developerKey=API_KEY)
    response = youtube.videos().list(
        part="snippet,statistics,contentDetails",
        id=video_id
    ).execute()

    if not response["items"]:
        return {}
    item = response["items"][0]
    snippet = item["snippet"]
    stats = item.get("statistics", {})
    details = item.get("contentDetails", {})

    return {
        "description": snippet.get("description", ""),
        "viewCount": stats.get("viewCount", "0"),
        "likeCount": stats.get("likeCount", "0"),
        "duration": details.get("duration", "")
    }


def get_transcript(video_id):
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = " ".join([t["text"] for t in transcript_list])
        return transcript_text
    except Exception:
        return "Transcript not available"


def export_to_csv(videos, filename="youtube_data.csv"):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Title", "Video ID", "URL", "Channel", "Publish Date",
            "Views", "Likes", "Duration", "Description", "Transcript"
        ])
        for v in videos:
            writer.writerow([
                v["title"],
                v["video_id"],
                f"https://www.youtube.com/watch?v={v['video_id']}",
                v["channel"],
                v["publish_date"],
                v.get("viewCount", ""),
                v.get("likeCount", ""),
                v.get("duration", ""),
                v.get("description", ""),
                v.get("transcript", "")
            ])
    print(f"✅ Data saved to {filename}")


def main():
    keyword = input("Enter keyword to search: ")
    print(f"Searching for videos about '{keyword}'...")
    videos = search_youtube_videos(keyword, max_results=10)

    for v in videos:
        print(f"Fetching details for {v['title']}...")
        v.update(get_video_details(v["video_id"]))
        v["transcript"] = get_transcript(v["video_id"])

    export_to_csv(videos, f"youtube_{keyword.replace(' ', '_')}.csv")


if __name__ == "__main__":
    main()
