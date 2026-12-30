from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.context import AppContext, Screen
from ciraim.gui.button import draw_button, is_clicked


@dataclass
class SettingsScreen(Screen):
    @staticmethod
    def create() -> "SettingsScreen":
        return SettingsScreen()

    @override
    def on_enter(self, context: AppContext):
        context.music.looping = True

    @override
    def update(self, context: AppContext):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_ESCAPE):
            context.switch_to_start(context.beatmap)
            return

    @override
    def draw(self, context: AppContext):

        rl.clear_background(rl.BLUE)

        rl.draw_text("Settings", 50, 50, 64, rl.WHITE)

        self.draw_fps_select(context)

    def draw_fps_select(self, context: AppContext):
        current_fps_index = context.settings.fps_list.index(context.settings.fps)

        fps_left_button = rl.Rectangle(50, 140, 50, 50)

        draw_button(fps_left_button, "<", font_size=48)

        if is_clicked(fps_left_button):
            context.settings.set_new_fps_index(current_fps_index - 1)
            rl.set_target_fps(context.settings.fps)

        fps_text = (
            f"{context.settings.fps} FPS" if context.settings.fps != 0 else "Unlimited"
        )
        rl.draw_text(
            fps_text,
            50 + 50 + 20 + 100 - rl.measure_text(fps_text, 32) // 2,
            150,
            32,
            rl.WHITE,
        )

        fps_right_button = rl.Rectangle(50 + 50 + 20 + 200 + 20, 140, 50, 50)

        draw_button(fps_right_button, ">", font_size=48)

        if is_clicked(fps_right_button):
            context.settings.set_new_fps_index(current_fps_index + 1)
            rl.set_target_fps(context.settings.fps)

    @override
    def on_exit(self, context: AppContext):
        context.settings.save()
