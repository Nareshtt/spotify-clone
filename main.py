import os
import csv
import re

SONG_FOLDER = "./songs"          # folder containing songs
OUTPUT_CSV = "songs_metadata.csv"

JUNK_WORDS = [
    "karaoke", "4k", "video", "lyrics",
    "official", "hd", "www", "tamilmachi"
]

def clean_text(text):
    text = text.lower()
    for word in JUNK_WORDS:
        text = re.sub(rf"\b{word}\b", "", text)
    text = re.sub(r"\(.*?\)|\[.*?\]", "", text)  # remove brackets
    text = re.sub(r"\s+", " ", text)
    return text.strip().title()

rows = []

for file in os.listdir(SONG_FOLDER):
    if not file.lower().endswith((".mp3", ".wav", ".flac", ".m4a")):
        continue

    name = os.path.splitext(file)[0]

    # split by hyphen
    parts = [clean_text(p) for p in name.split("-") if p.strip()]

    title = parts[0] if len(parts) > 0 else ""
    album = parts[1] if len(parts) > 1 else ""
    artists = ""

    if title:
        title = f"{title} original"

    rows.append([title, artists, album])

with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["title", "artists", "album"])
    writer.writerows(rows)

print(f"✅ CSV generated: {OUTPUT_CSV}")
