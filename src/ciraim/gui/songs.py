from dataclasses import dataclass

import pyray as rl

from ciraim.beatmaps import search_beatmap


@dataclass
class SongsHUD:
    songs_list: list[str]
    current_song: int = 0
    dirty: bool = False

    def find(self, title: str) -> int:
        return next((i for i, song in enumerate(self.songs_list) if song == title), 0)

    def refresh(self):
        title = self.songs_list[self.current_song]
        self.songs_list = search_beatmap()
        love = list(filter(lambda x: title == x, self.songs_list))

        if len(love) > 0:
            self.update(self.songs_list.index(love[0]))
        else:
            self.current_song = 0

    def add(self, index_delta: int):
        self.update(self.current_song + index_delta)

    def update(self, song: int):
        self.current_song = song % len(self.songs_list)

    def song(self) -> str:
        return self.songs_list[self.current_song]

    def draw(self):

        text = f"Song list [{self.current_song + 1}/{len(self.songs_list)}]:"
        rl.draw_text(
            text,
            rl.get_screen_width() - 10 - rl.measure_text(text, 24),
            rl.get_screen_height() // 2 - 28 * 6,
            round(24),
            rl.WHITE,
        )

        def strip_id(song: str) -> str:
            parts = song.split(" - ")[1:]
            if len(parts) > 0:
                return " - ".join(parts)
            return song

        for i, song in enumerate(
            self.songs_list[
                min(len(self.songs_list) - 12, max(0, self.current_song - 6))
                if len(self.songs_list) > 12
                else 0 : max(12, self.current_song + 7)
            ]
        ):
            text = f"{i + 1}. {strip_id(song)[:12]}"
            if len(text) > 14:
                text += "..."

            if i == self.current_song:
                text = "> " + text

            rl.draw_text(
                text,
                rl.get_screen_width() - 10 - rl.measure_text(text, 24),
                rl.get_screen_height() // 2 - 28 * (5 - i),
                24,
                rl.WHITE,
            )
