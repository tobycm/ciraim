import math
import os
import zipfile
from dataclasses import dataclass
from typing import Tuple

import pyray as rl
from osupyparser.osu.objects import Spinner
from osupyparser.osu.osu_parser import OsuFile

from ciraim.note import Note


@dataclass
class Beatmap:
    osu: OsuFile
    song: str
    background: str | None
    music: str
    combo_colours: list[rl.Color]

    cache_difficulty: float | None = None

    def load_notes(self) -> list[Note]:
        notes: list[Note] = []

        combo_colour = 0

        for hit_object in self.osu.hit_objects:
            if isinstance(hit_object, Spinner):
                continue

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

        return notes

    def difficulty(self) -> float:
        if self.cache_difficulty is not None:
            return self.cache_difficulty

        notes = self.load_notes()

        if len(notes) < 2:
            return 0.0
        strains = []
        for a, b in zip(notes, notes[1:]):
            dt = max((b.hit_object.start_time - a.hit_object.start_time) / 1000.0, 0.04)
            ang = abs((b.angle - a.angle + 180) % 360 - 180)
            strains.append((1.0 + ang / 45.0) / dt)  # speed + radial jump
        strains.sort(reverse=True)
        top = strains[
            : max(1, len(strains) // 10)
        ]  # top 10% hardest bursts (ignores breaks!)
        difficulty = round(math.sqrt(sum(top) / len(top)) * 1.1, 2)

        if self.cache_difficulty is None:
            self.cache_difficulty = difficulty

        return self.cache_difficulty


def find_file_by_extension(folder: str, extension: str) -> str:
    for file in os.listdir(folder):
        if file.endswith(extension):
            return f"{folder}/{file}"
    return ""


# handle loading, managing list of beatmaps, importing, and load caching
@dataclass
class BeatmapsManager:
    beatmaps: list[Beatmap]
    songs: list[str]
    beatmap_cache: dict[str, Beatmap]
    beatmaps_folder: str = "resources/beatmaps"

    def __init__(self):
        self.beatmaps = []
        self.songs = []
        self.beatmap_cache = {}

    def add_beatmap(self, beatmap: Beatmap):
        self.beatmaps.append(beatmap)

    def get_beatmap(self, index: int) -> Beatmap:
        return self.beatmaps[index]

    def load_beatmap(self, song: str | int) -> Beatmap:
        if isinstance(song, int):
            song = self.songs[song % len(self.songs)]

        if self.beatmap_cache.get(song) is not None:
            return self.beatmap_cache[song]

        beatmap_folder = f"{self.beatmaps_folder}/{song}"

        osu_filepath = find_file_by_extension(beatmap_folder, ".osu")
        osu_file = OsuFile(osu_filepath)
        osu_file.parse_file()

        beatmap = Beatmap(
            osu_file,
            song,
            f"{beatmap_folder}/{osu_file.background_file}"
            if osu_file.background_file
            else None,
            f"{beatmap_folder}/{osu_file.audio_filename}",
            [
                rl.Color(r, g, b, 255)
                for k, (r, g, b) in osu_file.colours.items()
                if k.startswith("Combo")
            ]
            or [rl.GOLD, rl.WHITE, rl.BEIGE],
        )

        beatmap.load_notes()
        beatmap.difficulty()

        self.beatmap_cache[song] = beatmap

        return beatmap

    def search_beatmaps(self) -> list[str]:
        self.songs = [
            f
            for f in os.listdir(self.beatmaps_folder)
            if os.path.isdir(f"{self.beatmaps_folder}/{f}")
        ]
        return self.songs

    def import_beatmap(self, path: str) -> bool:
        destination_folder = (
            f"{self.beatmaps_folder}/{os.path.splitext(os.path.basename(path))[0]}"
        )

        with zipfile.ZipFile(path, "r") as zip:
            zip.extractall(
                f"{self.beatmaps_folder}/{os.path.splitext(os.path.basename(path))[0]}"
            )

        osu_files: list[Tuple[OsuFile, str]] = [
            (
                OsuFile(f"{destination_folder}/{file}").parse_file(),
                f"{destination_folder}/{file}",
            )
            for file in os.listdir(destination_folder)
            if file.endswith(".osu")
        ]

        if not osu_files:
            print("No .osu file found in the extracted folder.")
            return False

        print(f"Found .osu files: {osu_files}")

        save = osu_files[0][1]
        max_diff = osu_files[0][0].od

        for osu, path in osu_files[1:]:
            if osu.od > max_diff:
                max_diff = osu.od

                os.remove(save)
                save = path
            else:
                os.remove(path)

        return True
