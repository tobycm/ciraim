from dataclasses import dataclass
from typing import Literal, override

import pyray as rl

from ciraim.beatmaps import Beatmap
from ciraim.context import AppContext
from ciraim.gui.beatmap_card import BeatmapCardHUD
from ciraim.gui.start_play_circle import StartPlayCircleHUD
from ciraim.screens import Screen
from ciraim.screens.song_select import SongSelectScreen
from ciraim.utils import draw_cover, mouse_angle


@dataclass
class StartScreen(Screen):
    beatmap: Beatmap

    music: rl.Music

    background: rl.Texture

    hitsound_sound: rl.Sound
    hitsound: rl.Sound

    play_circle: StartPlayCircleHUD

    starting_music_timer: float = 2.0

    state: Literal["starting", "playing"] = "starting"

    @staticmethod
    def create(beatmap: Beatmap) -> "StartScreen":
        music = rl.load_music_stream(beatmap.music)
        music.looping = False
        rl.set_music_volume(music, 0)
        background_image = (
            rl.load_image(beatmap.background)
            if beatmap.background is not None
            else None
        )

        if background_image is None or not rl.is_image_valid(background_image):
            background_image = rl.gen_image_color(360, 180, rl.BLACK)

        background = rl.load_texture_from_image(background_image)

        hitsound_sound = rl.load_sound("resources/sounds/soft-hitclap.wav")

        return StartScreen(
            beatmap=beatmap,
            music=music,
            hitsound_sound=hitsound_sound,
            hitsound=rl.load_sound_alias(hitsound_sound),
            background=background,
            play_circle=StartPlayCircleHUD(beatmap.combo_colours, beatmap.load_notes()),
        )

    @override
    def on_enter(self, context: AppContext):
        context.volume_hud.sounds.append(self.hitsound)
        context.volume_hud.update()
        pass

    @override
    def update(self, context: AppContext):
        rl.update_music_stream(self.music)

        if self.starting_music_timer > 0:
            self.starting_music_timer -= rl.get_frame_time()
            return

        if not rl.is_music_stream_playing(self.music):
            for note in self.play_circle.notes:
                note.judged = False
            rl.play_music_stream(self.music)

        if self.state == "starting":
            self.state = "playing"
            rl.play_music_stream(self.music)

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
                < 15
            ):
                note.judged = True
                rl.play_sound(self.hitsound)

    @override
    def draw(self, context: AppContext):
        draw_cover(self.background)
        self.play_circle.draw_play_circle()
        self.play_circle.draw_notes(rl.get_music_time_played(self.music))

        song_select_button = rl.Rectangle(
            int(rl.get_screen_width() // 2 - 200),
            int(rl.get_screen_height() // 2) - 100 // 2,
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
            rl.Color(155, 82, 42, 255),
            rl.Color(237, 83, 173, 255),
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

        rl.unload_music_stream(self.music)
        rl.unload_sound_alias(self.hitsound)
        rl.unload_sound(self.hitsound_sound)
