import pathlib
from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext, Screen
from ciraim.score import Score
from ciraim.utils import draw_cover, safe_path


@dataclass
class ScoreScreen(Screen):
    beatmap: Beatmap

    score: Score

    congrats: rl.Sound

    background: rl.Texture

    yay_played: bool = False

    @staticmethod
    def create(beatmap: Beatmap, score: Score) -> "ScoreScreen":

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
        rl.set_texture_filter(background, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)

        rl.unload_image(background_image)

        return ScoreScreen(
            beatmap=beatmap,
            score=score,
            congrats=rl.load_sound(
                safe_path(pathlib.Path("resources") / "sounds" / "yay.mp3")
            ),
            background=background,
        )

    @override
    def on_enter(self, context: AppContext):
        context.volume_hud.sounds.append(self.congrats)
        context.volume_hud.update()

    @override
    def update(self, context: AppContext):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_ESCAPE):
            context.switch_to_song_select(context.beatmap)
            return

    @override
    def draw(self, context: AppContext):
        if not self.yay_played:
            self.yay_played = True
            rl.play_sound(self.congrats)

        draw_cover(self.background)

        rl.draw_text(
            "Beatmap finished!",
            50,
            50,
            64,
            rl.WHITE,
        )

        text = f"Hits: {self.score.hits}/{self.score.total_notes}"
        text += f"\nBest Combo: {self.score.max_combo}"
        text += f"\nAccuracy: {self.score.accuracy:.2f}%"
        text += f"\n{self.beatmap.osu.title} - {self.beatmap.osu.artist}"
        text += f"\nMapped by {self.beatmap.osu.creator}"

        rl.draw_text(
            text,
            50,
            50 + 64 + 20,
            24,
            rl.WHITE,
        )

        rl.draw_text(
            self.score.grade,
            rl.get_screen_width() - rl.measure_text(self.score.grade, 256) - 50,
            50,
            256,
            rl.GOLD
            if self.score.grade == "S"
            else rl.GREEN
            if self.score.grade == "A" or self.score.grade == "A+"
            else rl.WHITE,
        )

        self.draw_replay_button(context)
        self.draw_back_button(context)

    def draw_replay_button(self, context: AppContext):
        replay_button = rl.Rectangle(
            rl.get_screen_width() - 200 - 50,
            rl.get_screen_height() - 70 - 50,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), replay_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_gameplay(self.beatmap)
            return

        rl.draw_rectangle(
            int(replay_button.x),
            int(replay_button.y),
            int(replay_button.width),
            int(replay_button.height),
            rl.SKYBLUE,
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                replay_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Replay",
            int(
                replay_button.x
                + replay_button.width // 2
                - rl.measure_text("Replay", 48) // 2
            ),
            int(replay_button.y + replay_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    def draw_back_button(self, context: AppContext):
        back_button = rl.Rectangle(
            rl.get_screen_width() - 200 - 50 - 200 - 20,
            rl.get_screen_height() - 70 - 50,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), back_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_song_select(self.beatmap)
            return

        rl.draw_rectangle(
            int(back_button.x),
            int(back_button.y),
            int(back_button.width),
            int(back_button.height),
            rl.ORANGE,
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                back_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Back",
            int(
                back_button.x
                + back_button.width // 2
                - rl.measure_text("Back", 48) // 2
            ),
            int(back_button.y + back_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    @override
    def on_exit(self, context: AppContext):
        context.volume_hud.sounds.remove(self.congrats)

        rl.unload_sound(self.congrats)

        rl.unload_texture(self.background)

        context.rpc_queue.put(
            {
                "activity_type": None,
                "state": None,
                "details": None,
                "large_image": None,
                "small_image": None,
                "large_text": None,
                "small_text": None,
                "start": None,
                "end": None,
            }
        )
