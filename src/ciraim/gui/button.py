import pyray as rl


def draw_button(
    rectangle: rl.Rectangle,
    text: str,
    color: rl.Color = rl.SKYBLUE,
    font_size: int = 48,
    text_color: rl.Color = rl.WHITE,
    border_color: rl.Color = rl.WHITE,
):

    hovered = rl.check_collision_point_rec(rl.get_mouse_position(), rectangle)

    rl.draw_rectangle(
        int(rectangle.x),
        int(rectangle.y),
        int(rectangle.width),
        int(rectangle.height),
        color,
    )

    rl.draw_text(
        text,
        int(rectangle.x + rectangle.width // 2 - rl.measure_text(text, font_size) // 2),
        int(rectangle.y + rectangle.height // 2 - font_size // 2),
        font_size,
        text_color,
    )

    if hovered:
        rl.draw_rectangle_lines_ex(
            rectangle,
            8,
            border_color,
        )


def is_clicked(rectangle: rl.Rectangle):
    hovered = rl.check_collision_point_rec(rl.get_mouse_position(), rectangle)
    return hovered and rl.is_mouse_button_pressed(rl.MouseButton.MOUSE_BUTTON_LEFT)
