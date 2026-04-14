import subprocess
import subprocess
import sys
import requests
import re
import json
import xml.etree.ElementTree as ET
import os

def scrape_youtube(video_url: str):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    response = requests.get(video_url, headers=headers)
    html = response.text

    match = re.search(r"ytInitialPlayerResponse\s*=\s*(\{.*?\});", html)
    if not match:
        print("❌ Could not find metadata JSON in page.")
        return None

    data = json.loads(match.group(1))
    # Debug: print top-level keys to see what is present
    print("DEBUG: playerResponse keys:", list(data.keys()))

    video_details = data.get("videoDetails", {})
    microformat = data.get("microformat", {}).get("playerMicroformatRenderer", {})

    result = {
        "video_id": video_details.get("videoId"),
        "title": video_details.get("title"),
        "author": video_details.get("author"),
        "channel_id": video_details.get("channelId"),
        "short_description": video_details.get("shortDescription"),
        "length_seconds": video_details.get("lengthSeconds"),
        "view_count": video_details.get("viewCount"),
        "publish_date": microformat.get("publishDate"),
        "upload_date": microformat.get("uploadDate"),
        "category": microformat.get("category"),
        "is_live": video_details.get("isLiveContent"),
        "url": video_url,
        "thumbnail": None,
        "transcript": None,
    }

    thumbs = video_details.get("thumbnail", {}).get("thumbnails", [])
    if thumbs:
        result["thumbnail"] = thumbs[-1]["url"]

    # Try to get caption tracks
    caption_tracks = (
        data.get("captions", {})
        .get("playerCaptionsTracklistRenderer", {})
        .get("captionTracks", [])
    )
    print("DEBUG: captionTracks:", caption_tracks)

    if not caption_tracks:
        # Try alternative JSON snippet
        alt_match = re.search(r'"captionTracks":(\[.*?\]),"videoDetails"', html)
        if alt_match:
            try:
                tracks = json.loads(alt_match.group(1))
                caption_tracks = tracks
                print("DEBUG: found alt captionTracks via regex")
            except Exception as e:
                print("⚠️ Error parsing alt captionTracks:", e)

    if caption_tracks:
        # Pick english if available
        transcript_url = None
        for track in caption_tracks:
            lang = track.get("languageCode", "")
            print("DEBUG: track language:", lang)
            if lang.startswith("en"):
                transcript_url = track.get("baseUrl")
                break
        if not transcript_url:
            transcript_url = caption_tracks[0].get("baseUrl")
        print("DEBUG: transcript_url:", transcript_url)

        if transcript_url:
            try:
                xml_resp = requests.get(transcript_url, headers=headers)
                xml = xml_resp.text
                root = ET.fromstring(xml)
                lines = []
                for t in root.findall("text"):
                    line = (t.text or "").replace("\n", " ").strip()
                    if line:
                        lines.append(line)
                result["transcript"] = " ".join(lines)
            except Exception as e:
                print("⚠️ Transcript fetch/parse failed:", e)
    else:
        print("ℹ️ This video has no transcript/captions available.")

    return result


if __name__ == "__main__":
    video="https://www.youtube.com/watch?v=2Fp1N6dof0Y"
    command = "onefilellm "+video
    # subprocess.run(["onefilellm", video, "--output", "motivation.one"])
    # subprocess.run([sys.executable, "-m", "onefilellm", video])
    subprocess.run(command , shell=True)

    # Read and print the generated file
    output_file = "/home/s/code/my/py/output.xml"
    if os.path.exists(output_file):
        try:
            with open(output_file, 'r', encoding='utf-8') as file:
                content = file.read()
                print("\nGenerated file content ('{}'):".format(output_file))
                print(content)
        except UnicodeDecodeError:
            print("Error: Unable to decode '{}'. Check file encoding.".format(output_file))

    info = scrape_youtube(video)
    if info:
        for k, v in info.items():
            if k == "transcript":
                if v:
                    print(f"{k}: {v[:300]}...")  # preview
                else:
                    print(f"{k}: (no transcript available)")
            else:
                print(f"{k}: {v}")

