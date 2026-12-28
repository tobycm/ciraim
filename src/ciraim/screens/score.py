from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.screens import Screen
from ciraim.utils import draw_cover


@dataclass
class ScoreScreen(Screen):
    beatmap: Beatmap

    congrats: rl.Sound

    background: rl.Texture

    yay_played: bool = False

    fade_out_timer: float = 2.0

    @staticmethod
    def create(beatmap: Beatmap) -> "ScoreScreen":

        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is not None and rl.is_image_valid(background_image):
            rl.image_resize(
                background_image,
                rl.get_screen_width() // 4,
                rl.get_screen_height() // 4,
            )
            rl.image_blur_gaussian(background_image, 6)
        else:
            background_image = rl.gen_image_color(1, 1, rl.BLACK)

        background = rl.load_texture_from_image(background_image)

        rl.unload_image(background_image)

        return ScoreScreen(
            beatmap=beatmap,
            congrats=rl.load_sound("resources/sounds/yay.mp3"),
            background=background,
        )

    @override
    def on_enter(self, context: AppContext):
        context.volume_hud.sounds.append(self.congrats)
        context.volume_hud.update()

    @override
    def update(self, context: AppContext):
        pass

    @override
    def draw(self, context: AppContext):
        if not self.yay_played:
            self.yay_played = True
            rl.play_sound(self.congrats)

        draw_cover(self.background)

        rl.draw_text(
            "Beatmap finished!",
            rl.get_screen_width() // 2 - rl.measure_text("Beatmap finished!", 64) // 2,
            rl.get_screen_height() // 2 - 128,
            64,
            rl.WHITE,
        )

        text = f"Hits: {context.last_score.hits}/{context.last_score.total_notes}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 - 20,
            20,
            rl.WHITE,
        )
        text = f"Best Combo: {context.last_score.max_combo}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 + 20,
            20,
            rl.WHITE,
        )

        text = f"{self.beatmap.osu.title} - {self.beatmap.osu.artist}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 + 60,
            20,
            rl.WHITE,
        )

        text = f"Mapped by {self.beatmap.osu.creator}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 + 100,
            20,
            rl.WHITE,
        )

        rl.draw_text(
            "Press ` to retry",
            10,
            10,
            20,
            rl.WHITE,
        )

        text = "Press = to quit"
        rl.draw_text(
            text,
            rl.get_screen_width() - 10 - rl.measure_text(text, 20),
            10,
            20,
            rl.WHITE,
        )

    @override
    def on_exit(self, context: AppContext):
        context.volume_hud.sounds.remove(self.congrats)

        rl.unload_sound(self.congrats)

        rl.unload_texture(self.background)
