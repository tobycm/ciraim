from dataclasses import dataclass
from typing import TYPE_CHECKING

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.screens.gameplay import GameplayScreen
from ciraim.utils import draw_cover

if TYPE_CHECKING:
    from ciraim.screens.song_select import SongSelectScreen


@dataclass
class BeatmapCardHUD:
    beatmap: Beatmap

    music: rl.Music

    background: rl.Texture

    last_click: float = 0.0

    @staticmethod
    def create(beatmap: Beatmap) -> "BeatmapCardHUD":
        music = rl.load_music_stream(beatmap.music)
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)
            text = "No Image"
            rl.image_draw_text(
                background_image,
                text,
                360 // 2 - rl.measure_text(text, 36) // 2,
                180 // 2 - 36 // 2,
                36,
                rl.WHITE,
            )
        else:
            rl.image_resize(
                background_image,
                background_image.width // 2,
                background_image.height // 2,
            )

        background = rl.load_texture_from_image(background_image)
        rl.unload_image(background_image)
        return BeatmapCardHUD(beatmap=beatmap, music=music, background=background)

    # each card is 360x360
    # picture is top half

    def draw(
        self,
        context: AppContext,
        song_select: "SongSelectScreen",
        center_pos: tuple[int, int],
    ):
        left_x = center_pos[0] - 180
        top_y = center_pos[1] - 180

        card = rl.Rectangle(left_x, top_y, 360, 360)

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), card)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            if song_select.current_music is not None:
                rl.stop_music_stream(song_select.current_music)
                context.volume_hud.musics.remove(song_select.current_music)

            # double click
            if rl.get_time() - self.last_click < 0.4:
                context.switch_screen(GameplayScreen.create(self.beatmap))
                return

            song_select.background = self.background

            self.last_click = rl.get_time()

            song_select.current_music = self.music
            context.volume_hud.musics.append(self.music)
            context.volume_hud.update()
            rl.play_music_stream(song_select.current_music)

        rl.draw_rectangle_rec(card, rl.DARKGRAY if not hovered else rl.LIGHTGRAY)

        # draw beatmap background
        image_rectangle = rl.Rectangle(left_x, top_y, 360, 180)

        draw_cover(self.background, image_rectangle)

        def wrap_text(text: str) -> str:
            wrapped = ""
            current = text

            max_length_per_line = 25

            while True:
                if len(current) > max_length_per_line:
                    wrapped += current[:max_length_per_line] + "\n"
                    current = current[max_length_per_line:]
                else:
                    wrapped += current
                    break
            return wrapped

        text = wrap_text(self.beatmap.osu.title)
        text += "\n"
        text += wrap_text(self.beatmap.osu.artist)
        text += "\n"
        text += f"Mapped by {self.beatmap.osu.creator}"
        text += "\n"
        text += f"Difficulty: {self.beatmap.difficulty()}*"

        # draw beatmap info
        rl.draw_text(text, int(left_x + 10), int(center_pos[1] + 20), 20, rl.WHITE)

    def unload(self):
        rl.unload_texture(self.background)
        rl.unload_music_stream(self.music)
