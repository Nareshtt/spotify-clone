"""
Configuration file for Song Downloader
"""

import os

# Project root directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SPOTIFY_CLONE_ROOT = os.path.dirname(PROJECT_ROOT)

# CSV file paths
CSV_FILES = {
    "tamil_hits": os.path.join(SPOTIFY_CLONE_ROOT, "90s_tamil_hits.csv"),
}

# Output directory
DOWNLOADS_DIR = os.path.join(PROJECT_ROOT, "downloads")

# Download settings
DOWNLOAD_SETTINGS = {
    "audio_quality": "0",
    "audio_format": "mp3",
    "max_retries": 3,
    "delay_between_downloads": 3,
    "limit_per_csv": None,
}

# yt-dlp options - using android client (works without PO token)
YDL_OPTS = {
    "format": "18",
    "postprocessors": [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "0",
        }
    ],
    "quiet": True,
    "no_warnings": True,
    "extract_flat": False,
    "nocheckcertificate": True,
    "extractor_retries": 3,
    "fragment_retries": 3,
    "extractor_args": {"youtube": "player_client=android"},
}
