from __future__ import annotations

from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.gui.beatmap_card import BeatmapCardHUD
from ciraim.screens import Screen
from ciraim.utils import draw_cover


@dataclass
class SongSelectScreen(Screen):
    cards: list[BeatmapCardHUD]

    beatmap: Beatmap | None = None
    background: rl.Texture | None = None
    current_music: rl.Music | None = None

    scroll_offset: float = 0.0

    max_scroll: float = 0.0

    @override
    def on_enter(self, context: AppContext):
        # context.volume_hud.musics.append(self.music)
        # context.volume_hud.update()
        # call this in children
        pass

    @override
    def update(self, context: AppContext):
        if self.current_music is not None:
            rl.update_music_stream(self.current_music)

        scroll = rl.get_mouse_wheel_move()
        self.scroll_offset += -scroll * 20
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))

        context.scroll_consumed = True

    @override
    def draw(self, context: AppContext):
        if self.background is not None:
            draw_cover(self.background, tint=rl.GRAY)

        # 50px margin, 360x360 cards
        # screen space on top and bottom for mods select and back buttons prolly
        rows = max(1, (rl.get_screen_height() - 100) // 410)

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

    @override
    def on_exit(self, context: AppContext):
        for card in self.cards:
            card.unload()
