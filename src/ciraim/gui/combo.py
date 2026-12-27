from dataclasses import dataclass

import pyray as rl


@dataclass
class ComboHUD:
    combo: int = 0
    best_combo: int = 0
    text_scale: float = 1.0

    notes_hit: int = 0

    def note_hit(self):
        self.notes_hit += 1
        self.combo += 1
        self.text_scale = 2.0
        self.update()

    def break_combo(self):
        self.combo = 0
        self.text_scale = 1.0
        self.update()

    def update(self, combo: int | None = None):
        if combo is None:
            combo = self.combo

        self.combo = combo

        if self.combo > self.best_combo:
            self.best_combo = self.combo

    def draw(self):
        if self.text_scale > 1:
            self.text_scale -= rl.get_frame_time()

        rl.draw_text(
            f"{self.combo}",
            rl.get_screen_width() // 2
            - rl.measure_text(f"{self.combo}", round(20 * self.text_scale)) // 2,
            rl.get_screen_height() // 2 - round(24 * self.text_scale) // 2,
            round(24 * self.text_scale),
            rl.WHITE,
        )
