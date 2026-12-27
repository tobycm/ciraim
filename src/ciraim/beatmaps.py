import os
import zipfile
from dataclasses import dataclass
from typing import Tuple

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


def import_beatmap(path: str) -> None:
    destination_folder = (
        f"{beatmapsFolder}/{os.path.splitext(os.path.basename(path))[0]}"
    )

    with zipfile.ZipFile(path, "r") as zip:
        zip.extractall(
            f"{beatmapsFolder}/{os.path.splitext(os.path.basename(path))[0]}"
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
        return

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


def search_beatmap() -> list[str]:
    return [
        f for f in os.listdir(beatmapsFolder) if os.path.isdir(f"{beatmapsFolder}/{f}")
    ]


def load_beatmap(song_name: str) -> Beatmap:
    beatmapFolder = f"{beatmapsFolder}/{song_name}"

    osu_file = OsuFile(find_file_by_extension(beatmapFolder, ".osu"))
    osu_file.parse_file()

    return Beatmap(
        osu_file,
        f"{beatmapFolder}/{osu_file.background_file}",
        f"{beatmapFolder}/{osu_file.audio_filename}",
    )
