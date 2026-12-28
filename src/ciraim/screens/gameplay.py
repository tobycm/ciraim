from dataclasses import dataclass
from typing import override

import pyray as rl
from pypresence.types import ActivityType

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext, Screen
from ciraim.gui.combo import ComboHUD
from ciraim.gui.hp import HPHUD
from ciraim.gui.play_circle import PlayCircleHUD
from ciraim.gui.progress import ProgressHUD
from ciraim.score import Score
from ciraim.utils import draw_cover, mouse_angle


@dataclass
class GameplayScreen(Screen):
    beatmap: Beatmap

    music: rl.Music

    hitsound_sound: rl.Sound
    hitsound: rl.Sound

    background: rl.Texture
    blurred_background: rl.Texture

    play_circle: PlayCircleHUD
    hp_hud: HPHUD
    progress_hud: ProgressHUD
    combo_hud: ComboHUD

    yay_played: bool = True

    playing: bool = True  # not playing is paused
    # state: Literal["playing", "paused"] = "playing"

    background_blurred: bool = False

    fade_out_timer: float = 2.0

    @staticmethod
    def create(beatmap: Beatmap) -> "GameplayScreen":
        hitsound_sound = rl.load_sound("resources/sounds/soft-hitclap.wav")

        music = rl.load_music_stream(beatmap.music)
        music.looping = False

        background: rl.Texture
        blurred_background: rl.Texture

        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is not None and rl.is_image_valid(background_image):
            background = rl.load_texture_from_image(background_image)
            rl.image_resize(
                background_image,
                rl.get_screen_width() // 4,
                rl.get_screen_height() // 4,
            )
            rl.image_blur_gaussian(background_image, 6)
            blurred_background = rl.load_texture_from_image(background_image)
            rl.set_texture_filter(
                blurred_background, rl.TextureFilter.TEXTURE_FILTER_BILINEAR
            )
            rl.unload_image(background_image)
        else:
            blank = rl.gen_image_color(1, 1, rl.BLACK)
            background = rl.load_texture_from_image(blank)
            blurred_background = rl.load_texture_from_image(blank)
            rl.unload_image(blank)

        return GameplayScreen(
            beatmap=beatmap,
            music=music,
            #
            hitsound_sound=hitsound_sound,
            hitsound=rl.load_sound_alias(hitsound_sound),
            #
            background=background,
            blurred_background=blurred_background,
            #
            play_circle=PlayCircleHUD(
                beatmap.combo_colours,
                notes=beatmap.load_notes(),
                approach_ms=round(1000 - beatmap.osu.ar * 50),
            ),
            hp_hud=HPHUD(),
            progress_hud=ProgressHUD(),
            combo_hud=ComboHUD(),
        )

    @override
    def on_enter(self, context: AppContext):
        context.volume_hud.musics.append(self.music)
        context.volume_hud.sounds.append(self.hitsound)
        context.volume_hud.update()

        context.rpc_queue.put(
            {
                "activity_type": ActivityType.PLAYING,
                "state": "Catching notes in ciraim",
                "details": f"Playing {self.beatmap.osu.title} by {self.beatmap.osu.artist}",
                "large_image": f"https://assets.ppy.sh/beatmaps/{self.beatmap.osu.beatmap_set_id}/covers/list@2x.jpg",
                "small_image": "ciraim_logo",
                "large_text": f"{self.beatmap.osu.title} by {self.beatmap.osu.artist}",
                "small_text": "Catching notes in ciraim",
                "start": None,
                "end": None,
            }
        )

        rl.play_music_stream(self.music)

    def grade(self, accuracy: float) -> str:
        if accuracy == 100.0:
            return "S"
        if accuracy >= 95.0:
            return "A+"
        if accuracy >= 90.0:
            return "A"
        if accuracy >= 80.0:
            return "B"
        if accuracy >= 70.0:
            return "C"
        return "D"

    @override
    def update(self, context: AppContext):
        rl.update_music_stream(self.music)

        if not rl.is_music_stream_playing(self.music) and self.playing:
            accuracy = self.combo_hud.notes_hit / len(self.play_circle.notes) * 100

            score = Score(
                self.combo_hud.notes_hit,
                len(self.play_circle.notes),
                self.combo_hud.best_combo,
                accuracy,
                self.grade(accuracy),
            )

            context.switch_to_score(self.beatmap, score)

        if not self.playing:
            return

        now = rl.get_music_time_played(self.music)
        now_ms = round(now * 1000)

        # score on note hit
        for note in self.play_circle.get_notes_window(now):
            # miss
            if now_ms > note.hit_object.start_time + 100 and not note.judged:
                self.combo_hud.break_combo()
                self.hp_hud.add(-5)
                note.judged = True

            # check hit window
            if not (
                now_ms - 50 <= note.hit_object.start_time <= now_ms + 50
                and not note.judged
            ):
                continue

            if abs((mouse_angle() - note.angle + 180) % 360 - 180) < 20:
                note.judged = True
                self.hp_hud.add(1)
                self.combo_hud.note_hit()
                rl.play_sound(self.hitsound)

    @override
    def draw(self, context: AppContext):
        now = rl.get_music_time_played(self.music)

        draw_cover(self.background if self.playing else self.blurred_background)

        if self.playing:
            self.play_circle.draw_play_circle()

            self.hp_hud.draw()
            self.play_circle.draw_notes(now)
            self.progress_hud.draw(now, rl.get_music_time_length(self.music))
            self.combo_hud.draw()

        if not self.playing:
            rl.draw_text(
                "Game Paused",
                rl.get_screen_width() // 2 - rl.measure_text("Game Paused", 20) // 2,
                rl.get_screen_height() // 2 - 10,
                20,
                rl.WHITE,
            )

    @override
    def on_exit(self, context: AppContext):
        context.volume_hud.musics.remove(self.music)
        context.volume_hud.sounds.remove(self.hitsound)

        rl.unload_music_stream(self.music)
        rl.unload_sound_alias(self.hitsound)
        rl.unload_sound(self.hitsound_sound)

        rl.unload_texture(self.background)
        rl.unload_texture(self.blurred_background)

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
