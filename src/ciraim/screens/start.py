import pathlib
import random
from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext, Screen
from ciraim.gui.button import draw_button, is_clicked
from ciraim.gui.progress import ProgressHUD
from ciraim.gui.start_play_circle import StartPlayCircleHUD
from ciraim.utils import centipede, draw_cover, mouse_angle, safe_path


@dataclass
class StartScreen(Screen):
    background: rl.Texture

    hitsound_sound: rl.Sound
    hitsound: rl.Sound

    play_circle: StartPlayCircleHUD

    progress_hud: ProgressHUD

    starting_music_timer: float = 0.0

    @staticmethod
    def create(beatmap: Beatmap) -> "StartScreen":
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)

        background = rl.load_texture_from_image(background_image)

        rl.unload_image(background_image)

        hitsound_sound = rl.load_sound(
            safe_path(pathlib.Path("resources") / "sounds" / "soft-hitclap.wav")
        )

        return StartScreen(
            hitsound_sound=hitsound_sound,
            hitsound=rl.load_sound_alias(hitsound_sound),
            background=background,
            play_circle=StartPlayCircleHUD(beatmap.combo_colours, beatmap.load_notes()),
            progress_hud=ProgressHUD(),
            starting_music_timer=0.1,
        )

    @override
    def on_enter(self, context: AppContext):
        context.music.looping = False

        context.volume_hud.sounds.append(self.hitsound)
        context.volume_hud.update(context.settings.volume)

    def load_new_beatmap(self, context: AppContext, beatmap: Beatmap):
        rl.unload_texture(self.background)

        context.volume_hud.musics.remove(context.music)
        rl.unload_music_stream(context.music)

        context.beatmap = beatmap
        context.music = rl.load_music_stream(beatmap.music)
        context.music.looping = False

        context.volume_hud.musics.append(context.music)
        context.volume_hud.update(context.settings.volume)

        background_image = (
            rl.load_image(context.beatmap.background)
            if context.beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)

        self.background = rl.load_texture_from_image(background_image)

        rl.unload_image(background_image)

        self.play_circle = StartPlayCircleHUD(
            context.beatmap.combo_colours, context.beatmap.load_notes()
        )

        self.starting_music_timer = 0.1

    @override
    def update(self, context: AppContext):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_ESCAPE):
            context.quit = True
            return

        new_beatmap: Beatmap | None = None
        if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT):
            new_beatmap = context.beatmaps_manager.load_beatmap(
                context.beatmaps_manager.songs.index(context.beatmap.song) - 1
            )
        if rl.is_key_pressed(rl.KeyboardKey.KEY_RIGHT):
            new_beatmap = context.beatmaps_manager.load_beatmap(
                context.beatmaps_manager.songs.index(context.beatmap.song) + 1
            )

        if self.starting_music_timer > 0:
            self.starting_music_timer -= rl.get_frame_time()
            if self.starting_music_timer <= 0:
                rl.play_music_stream(context.music)

        if (
            not rl.is_music_stream_playing(context.music)
            and self.starting_music_timer <= 0
        ):
            # new song
            random_song = random.choice(
                [
                    song
                    for song in context.beatmaps_manager.search_beatmaps()
                    if song != centipede and song != context.beatmap.song
                ]
            )

            new_beatmap = context.beatmaps_manager.load_beatmap(random_song)

        if new_beatmap is not None:
            self.load_new_beatmap(context, new_beatmap)

        now_ms = round(context.music_time * 1000)

        for note in self.play_circle.get_notes_window(context.music_time):
            # miss
            if now_ms > note.hit_object.start_time + 100 and not note.judged:
                note.judged = True

            # check hit window
            if not (
                now_ms - 50 <= note.hit_object.start_time <= now_ms + 50
                and not note.judged
            ):
                continue

            if (
                abs(
                    (mouse_angle(0, rl.get_screen_height() // 2) - note.angle / 3 + 180)
                    % 360
                    - 180
                )
                < 20
            ):
                note.judged = True
                rl.play_sound(self.hitsound)

    @override
    def draw(self, context: AppContext):
        draw_cover(self.background)
        self.play_circle.draw_play_circle()
        self.play_circle.draw_notes(context.music_time)

        rl.draw_text("Welcome to ciraim!", 10, 10, 64, rl.WHITE)

        self.progress_hud.draw(
            context.music_time,
            rl.get_music_time_length(context.music),
        )

        rl.draw_text(
            f"Now playing: {context.beatmap.osu.title if len(context.beatmap.osu.title) < 24 else context.beatmap.osu.title[:21] + '...'} - {context.beatmap.osu.artist}",
            10,
            80,
            28,
            rl.WHITE,
        )

        settings_button = rl.Rectangle(
            rl.get_screen_width() - 200 - 10,
            rl.get_screen_height() // 2 - 100 // 2 - 100 - 20,
            200,
            100,
        )

        draw_button(settings_button, "Settings", font_size=36)

        if is_clicked(settings_button):
            context.switch_to_settings()
            return

        self.draw_play_button(context)

    # special button, dont replace with draw_button
    def draw_play_button(self, context: AppContext):
        song_select_button = rl.Rectangle(
            rl.get_screen_width() - 200 - 10,
            rl.get_screen_height() // 2 - 100 // 2,
            200,
            100,
        )

        hovered = rl.check_collision_point_rec(
            rl.get_mouse_position(), song_select_button
        )
        clicked = hovered and rl.is_mouse_button_pressed(
            rl.MouseButton.MOUSE_BUTTON_LEFT
        )

        if clicked:
            context.switch_to_song_select(context.beatmap)
            return

        rl.draw_rectangle_gradient_h(
            int(song_select_button.x),
            int(song_select_button.y),
            int(song_select_button.width),
            int(song_select_button.height),
            rl.color_from_hsv((rl.get_time() * 90) % 360, 1.0, 1.0),
            rl.color_from_hsv((rl.get_time() * 90 + 45) % 360, 1.0, 1.0),
        )

        if hovered:
            rl.draw_rectangle_lines_ex(
                song_select_button,
                8,
                rl.WHITE,
            )

        rl.draw_text(
            "Play",
            int(
                song_select_button.x
                + song_select_button.width // 2
                - rl.measure_text("Play", 48) // 2
            ),
            int(song_select_button.y + song_select_button.height // 2 - 48 // 2),
            48,
            rl.WHITE,
        )

    @override
    def on_exit(self, context: AppContext):
        context.volume_hud.sounds.remove(self.hitsound)

        rl.unload_sound_alias(self.hitsound)
        rl.unload_sound(self.hitsound_sound)
        rl.unload_texture(self.background)
