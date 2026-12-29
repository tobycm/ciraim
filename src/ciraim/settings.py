import dataclasses
import json
import pathlib
from dataclasses import dataclass

from ciraim.utils import safe_path


@dataclass
class Settings:
    volume: int = 30
    fps: int = 360
    resolution: tuple[int, int] = (1280, 720)

    def save(self, file_path: pathlib.Path):
        with open(safe_path(file_path), "w", encoding="utf-8") as f:
            json.dump(dataclasses.asdict(self), f, indent=2)

    @staticmethod
    def load(file_path: pathlib.Path) -> "Settings":
        with open(safe_path(file_path), "r", encoding="utf-8") as f:
            data = json.load(f)
            return Settings(
                volume=data.get("volume", 30),
                fps=data.get("fps", 360),
                resolution=tuple(data.get("resolution", (1280, 720))),
            )
