from dataclasses import dataclass

import pyray as rl

from ciraim.note import Note
from ciraim.utils import mouse_angle


@dataclass
class PlayCircleHUD:
    combo_colours: list[rl.Color]
    notes: list[Note]

    combo_colour: int = 0
    approach_ms: int = 1000

    def get_notes_window(self, now: float) -> list[Note]:
        now_ms = round(now * 1000)

        return [
            note
            for note in self.notes
            if not note.judged
            and now_ms - 150 <= note.hit_object.start_time <= now_ms + self.approach_ms
        ]

    def draw_notes(self, now: float):
        now_ms = round(now * 1000)

        notes = self.get_notes_window(now)

        circle_radius = min(rl.get_screen_width(), rl.get_screen_height()) // 3

        # draw note
        for note in notes:
            if note.hit_object.start_time < now_ms:
                continue

            t = note.hit_object.start_time - now_ms
            r = t / self.approach_ms
            if r > 0.8:
                r = 0.8
            radius = circle_radius - r * circle_radius
            rl.draw_ring(
                (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
                radius - 5,
                radius + 5,
                note.angle - 20,
                note.angle + 20,
                64,
                self.combo_colours[note.combo_colour],
            )

    def draw_play_circle(self):
        angle = mouse_angle()

        circle_radius = min(rl.get_screen_width(), rl.get_screen_height()) // 3

        rl.draw_ring(
            (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
            circle_radius - 2,
            circle_radius + 2,
            0,
            360,
            256,
            rl.WHITE,
        )
        rl.draw_ring(
            (rl.get_screen_width() // 2, rl.get_screen_height() // 2),
            circle_radius - 6,
            circle_radius + 6,
            angle - 5,
            angle + 5,
            32,
            rl.BLUE,
        )
