from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Segment:
    start: float
    end: float
    text: str

@dataclass
class TranscriptionResult:
    text: str
    language: str
    language_probability: float
    duration: float
    segments: List[Segment]
