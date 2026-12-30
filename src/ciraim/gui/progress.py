from dataclasses import dataclass

import pyray as rl


@dataclass
class ProgressHUD:
    def draw(self, now, length):
        if now < 0:
            now = 0

        minutes = int(now // 60)
        seconds = int(now % 60)

        rl.draw_text(
            f"{minutes}:{seconds:02d}",
            10,
            rl.get_screen_height() - 40,
            20,
            rl.WHITE,
        )

        length_minutes = int(length // 60)
        length_seconds = int(length % 60)

        rl.draw_text(
            f"{length_minutes}:{length_seconds:02d}",
            rl.get_screen_width()
            - 10
            - rl.measure_text(f"{length_minutes}:{length_seconds:02d}", 20),
            rl.get_screen_height() - 40,
            20,
            rl.WHITE,
        )

        rl.draw_text(
            f"{int(now / length * 100)}%",
            rl.get_screen_width() // 2
            - rl.measure_text(f"{int(now / length * 100)}%", 20) // 2,
            rl.get_screen_height() - 40,
            20,
            rl.WHITE,
        )

        rl.draw_rectangle(
            0,
            rl.get_screen_height() - 20,
            round(now / length * rl.get_screen_width()),
            20,
            rl.WHITE,
        )
