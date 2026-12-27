import math
import time
from dataclasses import dataclass
from typing import Literal

import pyray as rl
from pypresence.types import ActivityType

from ciraim.beatmaps import Beatmap, load_beatmap
from ciraim.note import Note
from ciraim.rpc import RPCUpdate, rpc_queue


@dataclass
class BeatmapHUD:
    beatmap: Beatmap
    music: rl.Music
    background_image: rl.Image
    blurred_background_image: rl.Image
    background: rl.Texture

    combo_colours: list[rl.Color]
    all_notes: list[Note]

    rpc_object: RPCUpdate

    combo_colour: int = 0
    state: Literal["started", "playing", "paused", "dead", "finished"] = "started"
    background_blurred: bool = False
    approach_ms: int = 1000

    circle_radius: int = 300

    def load_notes(self):
        notes = []

        combo_colour = 0

        for hit_object in self.beatmap.osu_file.hit_objects:
            notes.append(
                Note(
                    hit_object,
                    math.atan2(hit_object.pos.y - 192, hit_object.pos.x - 256)
                    / math.pi
                    * 180,
                    combo_colour=combo_colour,
                )
            )
            if hit_object.new_combo:
                combo_colour = (combo_colour + 1) % len(self.combo_colours)

        self.all_notes = notes

        return

    @staticmethod
    def load_song(song: str) -> "BeatmapHUD":
        beatmap = load_beatmap(song)
        music = rl.load_music_stream(beatmap.music_file)
        background_image = rl.load_image(beatmap.background_file)
        blurred_background_image = rl.load_image(beatmap.background_file)
        rl.image_resize(
            blurred_background_image,
            rl.get_screen_width() // 4,
            rl.get_screen_height() // 4,
        )
        rl.image_blur_gaussian(blurred_background_image, 6)
        beatmap_hud = BeatmapHUD(
            beatmap,
            music,
            background_image,
            blurred_background_image,
            rl.load_texture_from_image(background_image),
            [
                rl.Color(r, g, b, 255)
                for k, (r, g, b) in beatmap.osu_file.colours.items()
                if k.startswith("Combo")
            ]
            or [rl.GOLD, rl.WHITE, rl.BEIGE],
            [],
            approach_ms=round(1000 - beatmap.osu_file.ar * 50),
            rpc_object={
                "activity_type": ActivityType.PLAYING,
                "state": "Catching notes in ciraim",
                "details": f"Playing {beatmap.osu_file.title} by {beatmap.osu_file.artist}",
                "large_image": f"https://assets.ppy.sh/beatmaps/{beatmap.osu_file.beatmap_set_id}/covers/list@2x.jpg",
                "small_image": "ciraim_logo",
                "large_text": f"{beatmap.osu_file.title} by {beatmap.osu_file.artist}",
                "small_text": "Catching notes in ciraim",
                "start": None,
                "end": None,
            },
        )
        beatmap_hud.music.looping = False
        beatmap_hud.load_notes()

        beatmap_hud.send_rpc(True)

        # print(len(beatmap_hud.all_notes))

        return beatmap_hud

    def unload(self):
        rl.unload_texture(self.background)
        rl.unload_music_stream(self.music)
        rl.unload_image(self.background_image)
        rl.unload_image(self.blurred_background_image)

    def send_rpc(self, no_time=False):
        rpc_object = self.rpc_object.copy()
        if no_time:
            rpc_object["start"] = None
            rpc_object["end"] = None
        else:
            rpc_object["start"] = round(
                (time.time() - rl.get_music_time_played(self.music)) * 1000
            )
            rpc_object["end"] = round(
                (time.time() + rl.get_music_time_length(self.music)) * 1000
            )
        rpc_queue.put(rpc_object)

    def draw(self):
        rl.update_music_stream(self.music)
        if not rl.is_music_stream_playing(self.music) and self.state == "playing":
            self.state = "finished"

        if rl.is_key_pressed(rl.KeyboardKey.KEY_SPACE):
            if self.state == "started":
                rl.play_music_stream(self.music)
                self.state = "playing"
                # self.send_rpc()
            elif self.state == "playing":
                rl.pause_music_stream(self.music)
                self.state = "paused"
                # self.send_rpc(True)
            elif self.state == "paused":
                rl.resume_music_stream(self.music)
                self.state = "playing"
                # self.send_rpc()

            print("State changed to:", self.state)

        rl.draw_texture_pro(
            self.background,
            rl.Rectangle(0, 0, self.background.width, self.background.height),
            rl.Rectangle(0, 0, rl.get_screen_width(), rl.get_screen_height()),
            (0, 0),
            0,
            rl.GRAY,
        )

    def draw_notes(self, notes: list[Note]):
        now = rl.get_music_time_played(self.music)

        now_ms = round(now * 1000)

        # draw note
        for note in notes:
            if note.hit_object.start_time < now_ms:
                continue

            t = note.hit_object.start_time - now_ms
            r = t / self.approach_ms
            if r > 0.8:
                r = 0.8
            radius = self.circle_radius - r * self.circle_radius
            rl.draw_ring(
                (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
                radius - 5,
                radius + 5,
                note.angle - 15,
                note.angle + 15,
                64,
                self.combo_colours[note.combo_colour],
            )

    def draw_play_circle(self):
        mouse_angle = self.mouse_angle()

        if self.state == "started" or self.state == "playing":
            rl.draw_ring(
                (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
                self.circle_radius - 2,
                self.circle_radius,
                0,
                360,
                64,
                rl.WHITE,
            )
            rl.draw_ring(
                (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
                self.circle_radius - 6,
                self.circle_radius + 6,
                mouse_angle - 15,
                mouse_angle + 15,
                32,
                rl.BLUE,
            )

    def mouse_angle(self):
        return (
            math.atan2(
                rl.get_mouse_y() - (rl.get_screen_height() // 2),
                rl.get_mouse_x() - (rl.get_screen_width() // 2),
            )
            * 180
            / math.pi
        )
