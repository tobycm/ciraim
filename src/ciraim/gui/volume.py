from dataclasses import dataclass
from typing import TYPE_CHECKING

import pyray as rl

if TYPE_CHECKING:
    pass


@dataclass
class VolumeHUD:
    musics: list[rl.Music]
    sounds: list[rl.Sound]

    animation_timer: float = 2.5
    save_debounce: float = 2.0

    _timer: float = 0.0
    _save_timer: float = 0.0
    _saved: bool = True
    radius: int = 50

    def update(
        self,
        volume: float,
        musics: list[rl.Music] | None = None,
        sounds: list[rl.Sound] | None = None,
    ):
        if musics is None:
            musics = self.musics
        if sounds is None:
            sounds = self.sounds

        for music in musics:
            rl.set_music_volume(music, volume / 100.0)

        for sound in sounds:
            rl.set_sound_volume(sound, volume / 100.0)

    def reset_animation_timer(self):
        self._timer = self.animation_timer

    def reset_save_debounce(self):
        self._save_timer = self.save_debounce
        self._saved = False

    def draw(self, volume: float):
        # draw volume
        color = rl.color_alpha(rl.WHITE, min(self._timer, 1.0))

        rl.draw_ring(
            (10 + self.radius, rl.get_screen_height() // 2),
            self.radius - 3,
            self.radius,
            -240,
            60,
            32,
            color,
        )

        rl.draw_ring(
            (10 + self.radius, rl.get_screen_height() // 2),
            self.radius - 6,
            self.radius,
            -240,
            -240 + volume / 100.0 * 300,
            32,
            color,
        )

        rl.draw_text(
            f"{volume:.0f}",
            10 + self.radius - rl.measure_text(f"{volume:.0f}", 20) // 2,
            rl.get_screen_height() // 2 - 10,
            20,
            color,
        )

        if self._timer > 0:
            self._timer -= rl.get_frame_time()

        if self._save_timer > 0:
            self._save_timer -= rl.get_frame_time()
