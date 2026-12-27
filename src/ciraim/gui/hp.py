from dataclasses import dataclass

import pyray as rl


@dataclass
class HPHUD:
    hp: int = 100

    def add(self, delta: int):
        self.hp += delta
        self.update()

    def update(self, hp: int | None = None):
        if hp is None:
            hp = self.hp

        self.hp = min(100, max(0, hp))

    def draw(self):
        rl.draw_rectangle(10, 10, self.hp * 2, 20, rl.SKYBLUE)
