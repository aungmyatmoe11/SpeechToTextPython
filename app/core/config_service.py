import json
import os
import logging
from app.models.app_config import AppConfig

logger = logging.getLogger(__name__)

class ConfigService:
    def __init__(self, config_path: str = "app/storage/config.json"):
        self.config_path = config_path
        self.config = AppConfig()
        self._ensure_storage_dir()
        self.load_config()

    def _ensure_storage_dir(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.config = AppConfig.from_dict(data)
            except Exception as e:
                logger.error(f"Failed to load config from {self.config_path}: {e}")
                self.save_config() # Create default
        else:
            self.save_config() # Create default

    def save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config.to_dict(), f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save config to {self.config_path}: {e}")

    def update_config(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        self.save_config()
