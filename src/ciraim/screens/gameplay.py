import pathlib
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
from ciraim.utils import draw_cover, mouse_angle, safe_path


@dataclass
class GameplayScreen(Screen):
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
        hitsound_sound = rl.load_sound(
            safe_path(pathlib.Path("resources") / "sounds" / "soft-hitclap.wav")
        )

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
        context.music.looping = False

        context.volume_hud.sounds.append(self.hitsound)
        context.volume_hud.update()

        context.rpc_queue.put(
            {
                "activity_type": ActivityType.PLAYING,
                "state": "Catching notes in ciraim",
                "details": f"Playing {context.beatmap.osu.title} by {context.beatmap.osu.artist}",
                "large_image": f"https://assets.ppy.sh/beatmaps/{context.beatmap.osu.beatmap_set_id}/covers/list@2x.jpg",
                "small_image": "ciraim_logo",
                "large_text": f"{context.beatmap.osu.title} by {context.beatmap.osu.artist}",
                "small_text": "Catching notes in ciraim",
                "start": None,
                "end": None,
            }
        )

        rl.stop_music_stream(context.music)
        rl.play_music_stream(context.music)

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
        if rl.is_key_pressed(rl.KeyboardKey.KEY_ESCAPE):
            if self.playing:
                rl.pause_music_stream(context.music)
            else:
                rl.resume_music_stream(context.music)

            self.playing = not self.playing

        if not rl.is_music_stream_playing(context.music) and self.playing:
            accuracy = self.combo_hud.notes_hit / len(self.play_circle.notes) * 100

            score = Score(
                self.combo_hud.notes_hit,
                len(self.play_circle.notes),
                self.combo_hud.best_combo,
                accuracy,
                self.grade(accuracy),
            )

            context.switch_to_score(context.beatmap, score)
            return

        if not self.playing:
            return

        now_ms = round(context.music_time * 1000)

        # score on note hit
        for note in self.play_circle.get_notes_window(context.music_time):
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
        draw_cover(self.background if self.playing else self.blurred_background)

        if self.playing:
            self.play_circle.draw_play_circle()

            self.hp_hud.draw()
            self.play_circle.draw_notes(context.music_time)
            self.progress_hud.draw(
                context.music_time, rl.get_music_time_length(context.music)
            )
            self.combo_hud.draw()

        if not self.playing:
            self.draw_paused(context)

    def draw_paused(self, context: AppContext):
        rl.draw_text(
            "Game Paused",
            rl.get_screen_width() // 2 - rl.measure_text("Game Paused", 64) // 2,
            rl.get_screen_height() // 2 - 64,
            64,
            rl.WHITE,
        )

        self.draw_restart_button(context)
        self.draw_quit_button(context)

    def draw_restart_button(self, context: AppContext):
        restart_button = rl.Rectangle(
            rl.get_screen_width() // 2 - 200 // 2,
            rl.get_screen_height() // 2,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), restart_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            self.hp_hud = HPHUD()
            self.combo_hud = ComboHUD()

            rl.stop_music_stream(context.music)
            rl.play_music_stream(context.music)

            for note in self.play_circle.notes:
                note.judged = False

            context.music_time = 0.0

            self.playing = True

            return

        rl.draw_rectangle(
            int(restart_button.x),
            int(restart_button.y),
            int(restart_button.width),
            int(restart_button.height),
            rl.SKYBLUE,
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                restart_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Restart",
            int(
                restart_button.x
                + restart_button.width // 2
                - rl.measure_text("Restart", 48) // 2
            ),
            int(restart_button.y + restart_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    def draw_quit_button(self, context: AppContext):
        quit_button = rl.Rectangle(
            rl.get_screen_width() // 2 - 200 // 2,
            rl.get_screen_height() // 2 + 90,
            200,
            70,
        )

        hovered = rl.check_collision_point_rec(rl.get_mouse_position(), quit_button)
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_song_select(context.beatmap)
            rl.play_music_stream(context.music)
            return

        rl.draw_rectangle(
            int(quit_button.x),
            int(quit_button.y),
            int(quit_button.width),
            int(quit_button.height),
            rl.ORANGE,
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                quit_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Quit",
            int(
                quit_button.x
                + quit_button.width // 2
                - rl.measure_text("Quit", 48) // 2
            ),
            int(quit_button.y + quit_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    @override
    def on_exit(self, context: AppContext):
        context.volume_hud.sounds.remove(self.hitsound)

        rl.unload_sound_alias(self.hitsound)
        rl.unload_sound(self.hitsound_sound)

        rl.unload_texture(self.background)
        rl.unload_texture(self.blurred_background)
