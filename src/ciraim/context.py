from abc import ABC, abstractmethod
from dataclasses import dataclass
from queue import Queue

import pyray as rl

import ciraim.rpc
from ciraim.beatmaps import Beatmap, BeatmapsManager
from ciraim.gui.volume import VolumeHUD
from ciraim.rpc import RPCUpdate
from ciraim.score import Score
from ciraim.settings import Settings


@dataclass
class Screen(ABC):
    @abstractmethod
    def on_enter(self, context: "AppContext"):
        pass

    @abstractmethod
    def update(self, context: "AppContext"):
        pass

    @abstractmethod
    def draw(self, context: "AppContext"):
        pass

    @abstractmethod
    def on_exit(self, context: "AppContext"):
        pass


@dataclass
class AppContext:
    volume_hud: VolumeHUD
    beatmaps_manager: BeatmapsManager
    screen: Screen
    settings: Settings

    beatmap: Beatmap
    music: rl.Music
    music_time: float = 0.0

    rpc_queue: Queue[RPCUpdate] = ciraim.rpc.rpc_queue

    scroll_consumed: bool = False

    quit: bool = False

    # remember to call on_enter for the first screen when using this context

    def apply_settings(self):
        self.volume_hud.update(self.settings.volume)

        rl.set_target_fps(self.settings.fps)

    def switch_screen(self, screen: Screen):
        self.screen.on_exit(self)
        self.screen = screen
        self.screen.on_enter(self)

    def switch_to_start(self, beatmap: Beatmap):
        from ciraim.screens.start import StartScreen

        self.switch_screen(StartScreen.create(beatmap))

    def switch_to_settings(self):
        from ciraim.screens.settings import SettingsScreen

        self.switch_screen(SettingsScreen())

    def switch_to_song_select(self, beatmap: Beatmap):
        from ciraim.screens.song_select import SongSelectScreen

        self.switch_screen(SongSelectScreen.create(self, beatmap))

    def switch_to_gameplay(self, beatmap: Beatmap):
        from ciraim.screens.gameplay import GameplayScreen

        self.switch_screen(screen=GameplayScreen.create(beatmap))

    def switch_to_score(self, beatmap: Beatmap, score: Score):
        from ciraim.screens.score import ScoreScreen

        self.switch_screen(ScoreScreen.create(beatmap, score))

    def update(self):
        rl.update_music_stream(self.music)

        if rl.is_music_stream_playing(self.music):
            self.music_time += rl.get_frame_time()
            audio_time = rl.get_music_time_played(self.music)

            if self.music_time > 0:
                drift = audio_time - self.music_time
                if abs(drift) > 0.1:
                    self.music_time = audio_time
                else:
                    self.music_time += drift * min(1.0, rl.get_frame_time() * 5.0)

        self.screen.update(self)

    def draw(self):
        self.screen.draw(self)
        self.volume_hud.draw(self.settings.volume)
