import json
import os
import logging
from typing import List, Dict, Any
import datetime
import uuid

logger = logging.getLogger(__name__)

class HistoryService:
    def __init__(self, history_path: str = "app/storage/history.json"):
        self.history_path = history_path
        self.history: List[Dict[str, Any]] = []
        self._ensure_storage_dir()
        self.load_history()

    def _ensure_storage_dir(self):
        os.makedirs(os.path.dirname(self.history_path), exist_ok=True)

    def load_history(self):
        if os.path.exists(self.history_path):
            try:
                with open(self.history_path, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load history from {self.history_path}: {e}")
                self.history = []
        else:
            self.history = []

    def save_history(self):
        try:
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save history to {self.history_path}: {e}")

    def add_entry(self, source_type: str, source_name: str, language: str, model: str, 
                  output_text: str, segments: List[Dict], duration_seconds: float, exported_paths: List[str]):
        entry = {
            "id": str(uuid.uuid4()),
            "source_type": source_type,
            "source_name": source_name,
            "created_at": datetime.datetime.now().isoformat(),
            "language": language,
            "model": model,
            "output_text": output_text,
            "segments": segments,
            "duration_seconds": duration_seconds,
            "exported_paths": exported_paths
        }
        self.history.append(entry)
        self.save_history()

    def get_all(self) -> List[Dict[str, Any]]:
        # Return sorted by newest first
        return sorted(self.history, key=lambda x: x.get("created_at", ""), reverse=True)

    def delete_entry(self, entry_id: str):
        self.history = [h for h in self.history if h["id"] != entry_id]
        self.save_history()

    def clear_all(self):
        self.history = []
        self.save_history()
