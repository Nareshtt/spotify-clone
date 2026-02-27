# Song Downloader

Automatically download songs from CSV files using YouTube search and yt-dlp.

## Features

- 📊 Reads songs from multiple CSV files
- 🔍 Searches YouTube for each song
- ⬇️ Downloads high-quality audio (192 kbps MP3)
- 📁 Organizes files by playlist
- 🎨 Beautiful progress display
- ⚡ Smart skip for existing files
- 🔄 Retry logic for failed downloads

## Setup

### 1. Create Virtual Environment with UV

```bash
cd /home/naresh/Projects/spotify_clone/song_downloader
uv venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
uv pip install -r requirements.txt
```

## Usage

### Download All Songs

```bash
python downloader.py
```

### Download Limited Number

```bash
# Download only first 10 songs from each CSV
python downloader.py --limit 10
```

### Custom Delay

```bash
# Add 5 second delay between downloads
python downloader.py --delay 5
```

### Combined Options

```bash
# Download first 5 songs with 3 second delay
python downloader.py --limit 5 --delay 3
```

## Configuration

Edit `config.py` to customize:

- **Audio Quality**: Default 192 kbps (change `audio_quality`)
- **Audio Format**: Default MP3 (change `audio_format`)
- **Download Delay**: Default 2 seconds
- **CSV Paths**: Update if files are moved

## Output Structure

```
downloads/
├── english_songs/
│   ├── Never Letting Go.mp3
│   ├── blue.mp3
│   └── ...
└── tamil_melodies/
    ├── Ava Enna.mp3
    ├── Malare.mp3
    └── ...
```

## Troubleshooting

### FFmpeg Not Found

Install FFmpeg:

```bash
sudo apt install ffmpeg  # Ubuntu/Debian
brew install ffmpeg      # macOS
```

### Rate Limiting

If you encounter rate limiting:

- Increase delay: `--delay 5`
- Download in smaller batches: `--limit 20`

### Download Failures

The script will retry failed downloads automatically. Check logs for specific errors.

## CSV Format

Expected CSV columns:

- `playlist`: Playlist name (used for folder organization)
- `title`: Song title
- `artists`: Artist names
- `album`: Album name (optional)

## Notes

- Downloaded files are skipped on subsequent runs
- Search uses both title and artist for better accuracy
- Files are saved with sanitized filenames
