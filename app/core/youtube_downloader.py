import yt_dlp
import os
import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)

class YoutubeDownloader:
    @staticmethod
    def download_audio(url: str, output_dir: str, progress_callback: Optional[Callable] = None) -> str:
        """
        Downloads the best audio from a YouTube URL to the specified directory.
        Returns the path to the downloaded file.
        """
        os.makedirs(output_dir, exist_ok=True)
        
        def yt_dlp_hook(d):
            if progress_callback and d['status'] == 'downloading':
                try:
                    # Calculate percentage
                    if 'total_bytes' in d and d['total_bytes'] > 0:
                        percent = int((d['downloaded_bytes'] / d['total_bytes']) * 100)
                        progress_callback(percent, f"Downloading audio... {percent}%")
                    elif 'total_bytes_estimate' in d and d['total_bytes_estimate'] > 0:
                        percent = int((d['downloaded_bytes'] / d['total_bytes_estimate']) * 100)
                        progress_callback(percent, f"Downloading audio... ~{percent}%")
                except Exception:
                    pass

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'progress_hooks': [yt_dlp_hook],
            'quiet': True,
            'no_warnings': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Extracting info for YouTube URL: {url}")
            info = ydl.extract_info(url, download=True)
            if info:
                # the filename after postprocessing will be title.mp3
                title = info.get('title', 'youtube_audio')
                ext = 'mp3'
                # Provide absolute path
                return os.path.join(output_dir, f"{title}.{ext}")
            else:
                raise RuntimeError("Failed to extract info from YouTube URL.")
