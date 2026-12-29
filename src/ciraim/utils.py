from __future__ import annotations

import math
import os
import pathlib

import pyray as rl

low_cortisol = "2510616 TIA feat. Le Thien Hieu - Ai Dua Em Ve (Cukak Remix) (Agnes Tachyon Low Cortisol Edit) (Cut Ver.)"
suisei = "1742920 Hoshimachi Suisei - TALALALALALALALALALALALAAAAA LALAAAAAAAAAAAAA"
centipede = "150945 Knife Party - Centipede"


def mouse_angle(from_x: int | None = None, from_y: int | None = None) -> float:
    if from_x is None:
        from_x = rl.get_screen_width() // 2

    if from_y is None:
        from_y = rl.get_screen_height() // 2

    return (
        math.atan2(
            rl.get_mouse_y() - from_y,
            rl.get_mouse_x() - from_x,
        )
        * 180
        / math.pi
    )


def draw_cover(
    cover: rl.Texture, rectangle: rl.Rectangle | None = None, tint: rl.Color = rl.GRAY
):
    if cover.width <= 0 or cover.height <= 0:
        # print("Attempted to draw a texture with non-positive dimensions.")
        return

    if rectangle is None:
        rectangle = rl.Rectangle(0, 0, rl.get_screen_width(), rl.get_screen_height())

    scale = max(rectangle.width / cover.width, rectangle.height / cover.height)
    new_width = rectangle.width / scale
    new_height = rectangle.height / scale

    rl.draw_texture_pro(
        cover,
        rl.Rectangle(
            (cover.width - new_width) / 2,
            (cover.height - new_height) / 2,
            new_width,
            new_height,
        ),
        rectangle,
        (0, 0),
        0,
        tint,
    )


def safe_path(p: pathlib.Path) -> str:
    resolved = str(pathlib.Path(p).resolve())
    if os.name == "nt" and not resolved.startswith("\\\\?\\"):
        return "\\\\?\\" + resolved
    return resolved
