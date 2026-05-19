from dataclasses import dataclass, field
from typing import Optional
import os

@dataclass
class AppConfig:
    default_model: str = "small"
    default_language: str = "auto"
    inference_device: str = "auto"  # auto, cuda, cpu
    inference_compute_type: str = "auto"  # auto, float16, int8, int8_float16
    output_folder: str = os.path.join(os.path.expanduser("~"), "Documents", "FreeSpeech")
    theme: str = "system" # light, dark, system
    auto_save_history: bool = True
    keep_temp_files: bool = False
    
    def to_dict(self):
        return {
            "default_model": self.default_model,
            "default_language": self.default_language,
            "inference_device": self.inference_device,
            "inference_compute_type": self.inference_compute_type,
            "output_folder": self.output_folder,
            "theme": self.theme,
            "auto_save_history": self.auto_save_history,
            "keep_temp_files": self.keep_temp_files
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            default_model=data.get("default_model", "small"),
            default_language=data.get("default_language", "auto"),
            inference_device=data.get("inference_device", "auto"),
            inference_compute_type=data.get("inference_compute_type", "auto"),
            output_folder=data.get("output_folder", os.path.join(os.path.expanduser("~"), "Documents", "FreeSpeech")),
            theme=data.get("theme", "system"),
            auto_save_history=data.get("auto_save_history", True),
            keep_temp_files=data.get("keep_temp_files", False)
        )
