from dataclasses import dataclass
from queue import Queue

import ciraim.rpc
from ciraim.beatmaps import BeatmapsManager
from ciraim.gui.volume import VolumeHUD
from ciraim.rpc import RPCUpdate
from ciraim.score import Score
from ciraim.screens import Screen


@dataclass
class AppContext:
    volume_hud: VolumeHUD
    beatmaps_manager: BeatmapsManager
    screen: Screen

    last_score: Score

    current_beatmap_index: int = 0

    rpc_queue: Queue[RPCUpdate] = ciraim.rpc.rpc_queue

    scroll_consumed: bool = False

    # remember to call on_enter for the first screen when using this context

    def switch_screen(self, screen: Screen):
        self.screen.on_exit(self)
        self.screen = screen
        self.screen.on_enter(self)

    def draw(self):
        self.screen.draw(self)
