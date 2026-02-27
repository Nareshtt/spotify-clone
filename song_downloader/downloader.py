#!/usr/bin/env python3
"""
Song Downloader - Downloads songs from CSV files using YouTube search
"""

import os
import sys
import time
import argparse
import pandas as pd
import yt_dlp
from pathlib import Path
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
)
from rich.table import Table
from config import CSV_FILES, DOWNLOADS_DIR, DOWNLOAD_SETTINGS, YDL_OPTS

console = Console()


class SongDownloader:
    """Download songs from YouTube based on CSV metadata"""

    def __init__(self, limit=None, delay=2):
        """
        Initialize downloader

        Args:
            limit: Maximum songs to download per CSV (None = all)
            delay: Delay between downloads in seconds
        """
        self.limit = limit or DOWNLOAD_SETTINGS["limit_per_csv"]
        self.delay = delay
        self.stats = {"total": 0, "downloaded": 0, "failed": 0, "skipped": 0}

    def read_csv(self, csv_path):
        """Read CSV file and return song list"""
        try:
            df = pd.read_csv(csv_path)
            console.print(
                f"[green]✓[/green] Loaded {len(df)} songs from {Path(csv_path).name}"
            )
            return df
        except Exception as e:
            console.print(f"[red]✗[/red] Error reading CSV: {e}")
            return None

    def create_search_query(self, row):
        """Create YouTube search query from song metadata"""
        title = row.get("title", "")
        artists = row.get("artists", "")

        # Combine title and artists for better search results
        query = f"{title} {artists}"
        return query.strip()

    def search_youtube(self, query, max_results=1):
        """Search YouTube and return first video URL"""
        try:
            search_query = f"ytsearch{max_results}:{query}"

            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": True,
                "extractor_args": {"youtube": "player_client=android"},
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                search_results = ydl.extract_info(search_query, download=False)

                # Handle android client response format
                if search_results:
                    # Check if entries exist (web client format)
                    if "entries" in search_results and search_results["entries"]:
                        first_result = search_results["entries"][0]
                        if first_result:
                            video_id = first_result.get("id")
                            return f"https://www.youtube.com/watch?v={video_id}"
                    # Check if it's a direct result (android client format)
                    elif search_results.get("id"):
                        video_id = search_results.get("id")
                        return f"https://www.youtube.com/watch?v={video_id}"

            return None
        except Exception as e:
            console.print(f"[yellow]⚠[/yellow] Search error: {e}")
            return None

    def sanitize_filename(self, filename):
        """Remove invalid characters from filename"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, "")
        return filename.strip()

    def download_audio(self, url, output_dir, song_title):
        """Download audio from YouTube URL"""
        try:
            # Create output directory if it doesn't exist
            os.makedirs(output_dir, exist_ok=True)

            # Sanitize filename
            safe_title = self.sanitize_filename(song_title)
            output_template = os.path.join(output_dir, f"{safe_title}.%(ext)s")

            # Set up download options
            ydl_opts = YDL_OPTS.copy()
            ydl_opts["outtmpl"] = output_template

            # Download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            return True
        except Exception as e:
            console.print(f"[red]✗[/red] Download error: {e}")
            return False

    def process_csv(self, csv_name, csv_path):
        """Process a single CSV file and download all songs"""
        console.print(f"\n[bold cyan]Processing: {csv_name}[/bold cyan]")

        # Read CSV
        df = self.read_csv(csv_path)
        if df is None:
            return

        # Apply limit if specified
        if self.limit:
            df = df.head(self.limit)
            console.print(f"[yellow]ℹ[/yellow] Limiting to first {self.limit} songs")

        # Create output directory for this playlist
        playlist_name = df["playlist"].iloc[0] if "playlist" in df.columns else csv_name
        output_dir = os.path.join(DOWNLOADS_DIR, self.sanitize_filename(playlist_name))

        # Process each song
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"Downloading from {csv_name}...", total=len(df))

            for idx, row in df.iterrows():
                self.stats["total"] += 1

                title = row.get("title", "Unknown")
                artists = row.get("artists", "Unknown")

                progress.update(task, description=f"[cyan]{title}[/cyan] - {artists}")

                # Check if already downloaded
                safe_title = self.sanitize_filename(title)
                mp3_path = os.path.join(output_dir, f"{safe_title}.mp3")

                if os.path.exists(mp3_path):
                    console.print(f"[yellow]⊙[/yellow] Already exists: {title}")
                    self.stats["skipped"] += 1
                    progress.advance(task)
                    continue

                # Search YouTube
                search_query = self.create_search_query(row)
                video_url = self.search_youtube(search_query)

                if not video_url:
                    console.print(f"[red]✗[/red] Not found: {title}")
                    self.stats["failed"] += 1
                    progress.advance(task)
                    continue

                # Download audio
                success = self.download_audio(video_url, output_dir, title)

                if success:
                    console.print(f"[green]✓[/green] Downloaded: {title}")
                    self.stats["downloaded"] += 1
                else:
                    console.print(f"[red]✗[/red] Failed: {title}")
                    self.stats["failed"] += 1

                progress.advance(task)

                # Delay to avoid rate limiting
                if idx < len(df) - 1:  # Don't delay after last song
                    time.sleep(self.delay)

    def run(self):
        """Run the downloader for all CSV files"""
        console.print("[bold green]🎵 Song Downloader Started[/bold green]\n")

        # Display configuration
        config_table = Table(title="Configuration")
        config_table.add_column("Setting", style="cyan")
        config_table.add_column("Value", style="green")
        config_table.add_row(
            "Limit per CSV", str(self.limit) if self.limit else "All songs"
        )
        config_table.add_row("Delay", f"{self.delay}s")
        config_table.add_row("Audio Format", DOWNLOAD_SETTINGS["audio_format"])
        config_table.add_row(
            "Audio Quality", f"{DOWNLOAD_SETTINGS['audio_quality']} kbps"
        )
        config_table.add_row("Output Directory", DOWNLOADS_DIR)
        console.print(config_table)

        # Process each CSV file
        for csv_name, csv_path in CSV_FILES.items():
            if not os.path.exists(csv_path):
                console.print(f"[red]✗[/red] CSV file not found: {csv_path}")
                continue

            self.process_csv(csv_name, csv_path)

        # Display final statistics
        console.print("\n[bold green]📊 Download Statistics[/bold green]")
        stats_table = Table()
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Count", style="green")
        stats_table.add_row("Total Songs", str(self.stats["total"]))
        stats_table.add_row("✓ Downloaded", str(self.stats["downloaded"]))
        stats_table.add_row("⊙ Skipped (exists)", str(self.stats["skipped"]))
        stats_table.add_row("✗ Failed", str(self.stats["failed"]))
        console.print(stats_table)

        console.print(
            f"\n[bold green]✓ Complete![/bold green] Files saved to: {DOWNLOADS_DIR}"
        )


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Download songs from CSV files using YouTube search",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download all songs from both CSV files
  python downloader.py

  # Download only first 10 songs from each CSV
  python downloader.py --limit 10

  # Download with 5 second delay between downloads
  python downloader.py --delay 5

  # Download first 5 songs with 3 second delay
  python downloader.py --limit 5 --delay 3
        """,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of songs to download per CSV file (default: all)",
    )

    parser.add_argument(
        "--delay",
        type=int,
        default=DOWNLOAD_SETTINGS["delay_between_downloads"],
        help=f"Delay between downloads in seconds (default: {DOWNLOAD_SETTINGS['delay_between_downloads']})",
    )

    args = parser.parse_args()

    # Create downloader and run
    downloader = SongDownloader(limit=args.limit, delay=args.delay)
    downloader.run()


if __name__ == "__main__":
    main()
