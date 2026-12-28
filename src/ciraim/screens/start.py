import random
from dataclasses import dataclass
from typing import override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.gui.beatmap_card import BeatmapCardHUD
from ciraim.gui.progress import ProgressHUD
from ciraim.gui.start_play_circle import StartPlayCircleHUD
from ciraim.screens import Screen
from ciraim.screens.song_select import SongSelectScreen
from ciraim.utils import centipede, draw_cover, mouse_angle


@dataclass
class StartScreen(Screen):
    beatmap: Beatmap

    music: rl.Music

    background: rl.Texture

    hitsound_sound: rl.Sound
    hitsound: rl.Sound

    play_circle: StartPlayCircleHUD

    progress_hud: ProgressHUD

    starting_music_timer: float = 2.0

    @staticmethod
    def create(beatmap: Beatmap) -> "StartScreen":
        music = rl.load_music_stream(beatmap.music)
        music.looping = False
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)

        background = rl.load_texture_from_image(background_image)

        rl.unload_image(background_image)

        hitsound_sound = rl.load_sound("resources/sounds/soft-hitclap.wav")

        return StartScreen(
            beatmap=beatmap,
            music=music,
            hitsound_sound=hitsound_sound,
            hitsound=rl.load_sound_alias(hitsound_sound),
            background=background,
            play_circle=StartPlayCircleHUD(beatmap.combo_colours, beatmap.load_notes()),
            progress_hud=ProgressHUD(),
        )

    @override
    def on_enter(self, context: AppContext):
        context.volume_hud.musics.append(self.music)
        context.volume_hud.sounds.append(self.hitsound)
        context.volume_hud.update()

    def load_new_beatmap(self, context: AppContext, beatmap: Beatmap):
        rl.unload_texture(self.background)

        context.volume_hud.musics.remove(self.music)
        rl.unload_music_stream(self.music)

        self.beatmap = beatmap
        self.music = rl.load_music_stream(beatmap.music)
        self.music.looping = False

        context.volume_hud.musics.append(self.music)
        context.volume_hud.update()

        background_image = (
            rl.load_image(self.beatmap.background)
            if self.beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)

        self.background = rl.load_texture_from_image(background_image)

        rl.unload_image(background_image)

        self.play_circle = StartPlayCircleHUD(
            self.beatmap.combo_colours, self.beatmap.load_notes()
        )

        self.starting_music_timer = 2.0

    @override
    def update(self, context: AppContext):
        rl.update_music_stream(self.music)

        new_beatmap: Beatmap | None = None
        if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT):
            new_beatmap = context.beatmaps_manager.load_beatmap(
                context.beatmaps_manager.songs.index(self.beatmap.song) - 1
            )
        if rl.is_key_pressed(rl.KeyboardKey.KEY_RIGHT):
            new_beatmap = context.beatmaps_manager.load_beatmap(
                context.beatmaps_manager.songs.index(self.beatmap.song) + 1
            )

        if self.starting_music_timer > 0:
            self.starting_music_timer -= rl.get_frame_time()
            if self.starting_music_timer <= 0:
                rl.play_music_stream(self.music)

        if (
            not rl.is_music_stream_playing(self.music)
            and self.starting_music_timer <= 0
        ):
            # new song
            random_song = random.choice(
                [
                    song
                    for song in context.beatmaps_manager.search_beatmaps()
                    if song != centipede and song != self.beatmap.song
                ]
            )

            new_beatmap = context.beatmaps_manager.load_beatmap(random_song)

        if new_beatmap is not None:
            self.load_new_beatmap(context, new_beatmap)

        now = rl.get_music_time_played(self.music)
        now_ms = round(now * 1000)

        for note in self.play_circle.get_notes_window(now):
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
        self.play_circle.draw_notes(rl.get_music_time_played(self.music))
        self.draw_play_button(context)

        rl.draw_text("Welcome to ciraim!", 10, 10, 64, rl.WHITE)

        self.progress_hud.draw(
            rl.get_music_time_played(self.music), rl.get_music_time_length(self.music)
        )

        rl.draw_text(
            f"Now playing: {self.beatmap.osu.title if len(self.beatmap.osu.title) < 24 else self.beatmap.osu.title[:21] + '...'} - {self.beatmap.osu.artist}",
            10,
            80,
            28,
            rl.WHITE,
        )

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
            context.switch_screen(
                SongSelectScreen(
                    [
                        BeatmapCardHUD.create(
                            context.beatmaps_manager.load_beatmap(song)
                        )
                        for song in context.beatmaps_manager.search_beatmaps()
                    ]
                )
            )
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
        context.volume_hud.musics.remove(self.music)
        context.volume_hud.sounds.remove(self.hitsound)

        rl.unload_music_stream(self.music)
        rl.unload_sound_alias(self.hitsound)
        rl.unload_sound(self.hitsound_sound)
