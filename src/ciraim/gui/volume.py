from dataclasses import dataclass

import pyray as rl


@dataclass
class VolumeHUD:
    musics: list[rl.Music]
    sounds: list[rl.Sound]

    volume: float = 50.0
    timer: float = 0.0
    radius: int = 50

    def add(self, delta: float):
        self.volume += delta
        self.update()

    def update(
        self,
        volume: float | None = None,
        musics: list[rl.Music] | None = None,
        sounds: list[rl.Sound] | None = None,
    ):
        if volume is None:
            volume = self.volume
        if musics is None:
            musics = self.musics
        if sounds is None:
            sounds = self.sounds

        self.volume = min(100, max(0, volume))

        for music in musics:
            rl.set_music_volume(music, self.volume / 100.0)

        for sound in sounds:
            rl.set_sound_volume(sound, self.volume / 100.0)

    def reset_timer(self):
        self.timer = 2.5

    def draw(self):
        # draw volume
        color = rl.color_alpha(rl.WHITE, min(self.timer, 1.0))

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
            -240 + self.volume / 100.0 * 300,
            32,
            color,
        )

        rl.draw_text(
            f"{self.volume:.0f}",
            10 + self.radius - rl.measure_text(f"{self.volume:.0f}", 20) // 2,
            rl.get_screen_height() // 2 - 10,
            20,
            color,
        )

        if self.timer > 0:
            self.timer -= rl.get_frame_time()
