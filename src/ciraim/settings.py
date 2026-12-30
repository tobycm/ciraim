import dataclasses
import json
import pathlib
from dataclasses import dataclass, field

from ciraim.utils import safe_path


@dataclass
class Settings:
    volume: float = 30.0
    fps: int = 480
    fps_list: list[int] = field(
        default_factory=lambda: [15, 30, 60, 120, 240, 480, 960, 0]
    )
    resolution: tuple[int, int] = (1280, 720)

    settings_file: pathlib.Path = pathlib.Path("ciraim-settings.json")

    def save(self, file_path: pathlib.Path | None = None):
        with open(
            safe_path(file_path or self.settings_file), "w", encoding="utf-8"
        ) as f:
            data = dataclasses.asdict(self)

            data.pop("fps_list")
            data.pop("settings_file")

            json.dump(data, f, indent=2)

        print(
            "Settings saved successfully at", safe_path(file_path or self.settings_file)
        )

    @staticmethod
    def load(file_path: pathlib.Path) -> "Settings":
        try:
            with open(safe_path(file_path), "r", encoding="utf-8") as f:
                data = json.load(f)
                return Settings(
                    volume=data.get("volume", 30),
                    fps=data.get("fps", 360),
                    resolution=tuple(data.get("resolution", (1280, 720))),
                    settings_file=file_path,
                )

        except (FileNotFoundError, json.JSONDecodeError):
            return Settings()

    def set_new_fps_index(self, new_fps_index: int):
        self.fps = self.fps_list[new_fps_index % len(self.fps_list)]

    def set_new_fps(self, new_fps: int):
        if new_fps in self.fps_list:
            self.fps = new_fps
