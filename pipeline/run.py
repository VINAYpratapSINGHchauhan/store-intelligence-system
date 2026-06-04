import os, glob
from .pipeline import process_video

if __name__ == "__main__":
    video_path = os.getenv("VIDEO_PATH", "./data/videos")
    store_id   = os.getenv("STORE_ID", "store_001")
    api_url    = os.getenv("API_URL", "http://localhost:8000")

    videos = glob.glob(f"{video_path}/*.mp4")
    if not videos:
        print(f"No .mp4 files found in {video_path}")
    for v in sorted(videos):
        print(f"Processing: {v}")
        process_video(v, store_id, api_url)