from dataclasses import dataclass

import pyray as rl


@dataclass
class StartHUD:
    title: str
    artist: str
    creator: str

    def draw(self):
        text = f"{self.title}\n{self.artist}"
        rl.draw_text(
            text,
            10,
            10,
            20,
            rl.WHITE,
        )

        text = f"Mapped by {self.creator}"
        rl.draw_text(
            text,
            rl.get_screen_width() - 10 - rl.measure_text(text, 20),
            10,
            20,
            rl.WHITE,
        )

        rl.draw_text(
            "Press SPACE to start",
            rl.get_screen_width() // 2
            - rl.measure_text("Press SPACE to start", 32) // 2,
            rl.get_screen_height() // 2 - 16,
            32,
            rl.WHITE,
        )
