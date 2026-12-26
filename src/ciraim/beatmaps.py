import os
from dataclasses import dataclass

from osupyparser.osu.osu_parser import OsuFile


@dataclass
class Beatmap:
    osu_file: OsuFile
    background_file: str
    music_file: str


beatmapsFolder = "resources/beatmaps"


def find_file_by_extension(folder: str, extension: str) -> str:
    for file in os.listdir(folder):
        if file.endswith(extension):
            return f"{folder}/{file}"
    return ""


def load_beatmap(song_name: str) -> Beatmap:
    beatmapFolder = f"{beatmapsFolder}/{song_name}"

    osu_file = OsuFile(find_file_by_extension(beatmapFolder, ".osu"))
    osu_file.parse_file()

    return Beatmap(
        osu_file,
        f"{beatmapFolder}/{osu_file.background_file}",
        f"{beatmapFolder}/{osu_file.audio_filename}",
    )
