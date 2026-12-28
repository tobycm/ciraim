from dataclasses import dataclass
from typing import TYPE_CHECKING

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.utils import draw_cover

if TYPE_CHECKING:
    from ciraim.screens.song_select import SongSelectScreen


@dataclass
class BeatmapCardHUD:
    beatmap: Beatmap

    background: rl.Texture

    last_click: float = 0.0

    @staticmethod
    def create(beatmap: Beatmap) -> "BeatmapCardHUD":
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
        return BeatmapCardHUD(beatmap=beatmap, background=background)

    # each card is 360x360
    # picture is top half

    def draw(
        self,
        context: "AppContext",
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
            song_select.new_select(context, self.beatmap)

            # double click
            if rl.get_time() - self.last_click < 0.4:
                context.switch_to_gameplay(self.beatmap)
                return

            self.last_click = rl.get_time()

        rl.draw_rectangle_rec(card, rl.DARKGRAY)

        # draw beatmap background
        image_rectangle = rl.Rectangle(left_x, top_y, 360, 180)

        draw_cover(self.background, image_rectangle)

        def wrap_text(text: str) -> str:
            wrapped = ""
            current = text

            max_length_per_line = 24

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
        rl.draw_text(text, int(left_x + 20), int(center_pos[1] + 20), 20, rl.WHITE)

        if hovered:
            rl.draw_rectangle_lines_ex(card, 8, rl.WHITE)

    def unload(self):
        rl.unload_texture(self.background)
