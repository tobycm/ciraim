from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.context import AppContext, Screen


@dataclass
class SettingsScreen(Screen):
    @staticmethod
    def create() -> "SettingsScreen":
        return SettingsScreen()

    @override
    def on_enter(self, context: AppContext): ...

    @override
    def update(self, context: AppContext): ...

    @override
    def draw(self, context: AppContext): ...

    def draw_fps_select(self, context: AppContext):

        rl.set_target_fps(context.settings.fps)

    @override
    def on_exit(self, context: AppContext): ...
