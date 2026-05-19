import json
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class Exporter:
    @staticmethod
    def _format_timestamp(seconds: float, use_comma: bool = True) -> str:
        """Format seconds into HH:MM:SS,mmm or HH:MM:SS.mmm"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        
        separator = "," if use_comma else "."
        return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"

    @staticmethod
    def export_txt(text: str, output_path: str):
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)

    @staticmethod
    def export_srt(segments: List[Dict[str, Any]], output_path: str):
        with open(output_path, "w", encoding="utf-8") as f:
            for i, segment in enumerate(segments, start=1):
                start = Exporter._format_timestamp(segment["start"], use_comma=True)
                end = Exporter._format_timestamp(segment["end"], use_comma=True)
                f.write(f"{i}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{segment['text']}\n\n")

    @staticmethod
    def export_vtt(segments: List[Dict[str, Any]], output_path: str):
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("WEBVTT\n\n")
            for segment in segments:
                start = Exporter._format_timestamp(segment["start"], use_comma=False)
                end = Exporter._format_timestamp(segment["end"], use_comma=False)
                f.write(f"{start} --> {end}\n")
                f.write(f"{segment['text']}\n\n")

    @staticmethod
    def export_json(data: Dict[str, Any], output_path: str):
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
