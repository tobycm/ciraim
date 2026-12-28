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

    circle_radius: int = 300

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
        angle = mouse_angle()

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
            angle - 15,
            angle + 15,
            32,
            rl.BLUE,
        )
