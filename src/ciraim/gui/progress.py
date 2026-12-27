from dataclasses import dataclass

import pyray as rl


@dataclass
class ProgressHUD:
    music: rl.Music

    def draw(self):
        now = rl.get_music_time_played(self.music)

        rl.draw_text(
            f"{now:.2f}",
            rl.get_screen_width() // 2 - rl.measure_text(f"{now:.2f}", 20) // 2,
            rl.get_screen_height() - 40,
            20,
            rl.WHITE,
        )

        rl.draw_rectangle(
            0,
            rl.get_screen_height() - 20,
            round(now / rl.get_music_time_length(self.music) * rl.get_screen_width()),
            20,
            rl.WHITE,
        )
