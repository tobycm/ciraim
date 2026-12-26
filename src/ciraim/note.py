from dataclasses import dataclass

from osupyparser.osu.objects import HitObject


@dataclass
class Note:
    hit_object: HitObject
    angle: float = 0
    judged: bool = False
    combo_colour: int = 0
