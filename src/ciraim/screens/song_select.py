from __future__ import annotations

from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext, Screen
from ciraim.gui.beatmap_card import BeatmapCardHUD
from ciraim.utils import draw_cover


@dataclass
class SongSelectScreen(Screen):
    cards: list[BeatmapCardHUD]

    background: rl.Texture

    scroll_offset: float = 0.0

    max_scroll: float = 0.0

    @staticmethod
    def create(context: AppContext, beatmap: Beatmap) -> "SongSelectScreen":
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(1, 1, rl.BLACK)

        background = rl.load_texture_from_image(background_image)
        rl.unload_image(background_image)

        return SongSelectScreen(
            background=background,
            cards=[
                BeatmapCardHUD.create(context.beatmaps_manager.load_beatmap(song))
                for song in context.beatmaps_manager.search_beatmaps()
            ],
        )

    @override
    def on_enter(self, context: AppContext):
        if not rl.is_music_stream_playing(context.music):
            rl.play_music_stream(context.music)
        context.music.looping = True

    @override
    def update(self, context: AppContext):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_ESCAPE):
            context.switch_to_start(context.beatmap)
            return

        scroll = rl.get_mouse_wheel_move()
        self.scroll_offset += -scroll * 50
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))

        context.scroll_consumed = True

    def new_select(self, context: AppContext, beatmap: Beatmap):
        if context.beatmap.song == beatmap.song:
            return

        context.volume_hud.musics.remove(context.music)
        rl.unload_music_stream(context.music)
        rl.unload_texture(self.background)

        context.beatmap = beatmap

        context.music = rl.load_music_stream(beatmap.music)
        context.volume_hud.musics.append(context.music)
        context.volume_hud.update()
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(1, 1, rl.BLACK)

        self.background = rl.load_texture_from_image(background_image)
        rl.unload_image(background_image)

        rl.play_music_stream(context.music)

        self.on_enter(context)

    @override
    def draw(self, context: AppContext):
        if self.background is not None:
            draw_cover(self.background, tint=rl.GRAY)

        # 50px margin, 360x360 cards
        # 200px screen space on top and bottom for mods select and back buttons prolly
        rows = max(1, (rl.get_screen_height() - 200) // 410)

        self.max_scroll = (len(self.cards) // rows) * 410 + 50 - rl.get_screen_width()

        for i, card in enumerate(self.cards):
            current_column = i // rows + 1
            current_row = i % rows + 1

            pos_x = current_column * 410 - int(self.scroll_offset)
            pos_y = current_row * 410

            if pos_x < 0 or pos_x - 360 >= rl.get_screen_width():
                continue

            card.draw(
                context,
                self,
                center_pos=(pos_x - 360 // 2, pos_y - 360 // 2),
            )

        self.draw_back_button(context)
        self.draw_play_button(context)

    def draw_back_button(self, context: AppContext):
        back_button = rl.Rectangle(
            50,
            rl.get_screen_height() - 70 - 50,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), back_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_start(context.beatmap)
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

    def draw_play_button(self, context: AppContext):
        play_button = rl.Rectangle(
            rl.get_screen_width() - 200 - 50,
            rl.get_screen_height() - 70 - 50,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), play_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_gameplay(context.beatmap)
            return

        rl.draw_rectangle(
            int(play_button.x),
            int(play_button.y),
            int(play_button.width),
            int(play_button.height),
            rl.GREEN,
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                play_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Play",
            int(
                play_button.x
                + play_button.width // 2
                - rl.measure_text("Play", 48) // 2
            ),
            int(play_button.y + play_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    @override
    def on_exit(self, context: AppContext):
        rl.unload_texture(self.background)

        for card in self.cards:
            card.unload()
