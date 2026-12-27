from dataclasses import dataclass

import pyray as rl


@dataclass
class StartHUD:
    started: bool = False
    timer: float = 3.0

    def draw(self):

        if self.timer > 0:
            rl.draw_text(
                "Press SPACE to start",
                rl.get_screen_width() // 2
                - rl.measure_text("Press SPACE to start", 32) // 2,
                10,
                32,
                rl.color_alpha(rl.WHITE, self.timer / 3.0),
            )

        if self.started:
            self.timer -= rl.get_frame_time()
