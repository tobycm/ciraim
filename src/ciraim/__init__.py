import math

import pyray as rl

from ciraim.beatmaps import load_beatmap

width = 1280
height = 720

volume = 50

circle_radius = 300

hp = 100


print("Hello from ciraim!")


volume_ring_radius = 50

volume_hud_timer = 0.0


rl.set_config_flags(rl.ConfigFlags.FLAG_WINDOW_HIGHDPI)
rl.init_window(width, height, "Ciraim")
rl.init_audio_device()

not_enough = load_beatmap("2626743 Ellisar - NOT ENOUGH")

background = rl.load_texture(not_enough.background_file)
music = rl.load_music_stream(not_enough.music_file)

rl.set_music_volume(music, volume / 100.0)
rl.play_music_stream(music)

rl.set_exit_key(rl.KeyboardKey.KEY_EQUAL)


while not rl.window_should_close():
    rl.update_music_stream(music)

    scroll = rl.get_mouse_wheel_move()
    if scroll != 0.0:
        volume += scroll
        volume = min(max(volume, 0), 100)
        rl.set_music_volume(music, volume / 100.0)
        volume_hud_timer = 2.5

    rl.begin_drawing()

    # draw background
    rl.draw_texture_pro(
        background,
        rl.Rectangle(0, 0, background.width, background.height),
        rl.Rectangle(0, 0, width, height),
        (0, 0),
        0,
        rl.GRAY,
    )

    # draw play circle
    mouse_angle_from_middle = (
        math.atan2(rl.get_mouse_y() - (height // 2), rl.get_mouse_x() - (width // 2))
        * 180
        / math.pi
    )

    rl.draw_ring(
        (width // 2, height // 2),
        circle_radius - 2,
        circle_radius,
        0,
        360,
        64,
        rl.WHITE,
    )
    rl.draw_ring(
        (width // 2, height // 2),
        circle_radius - 6,
        circle_radius + 6,
        mouse_angle_from_middle - 25,
        mouse_angle_from_middle + 25,
        32,
        rl.BLUE,
    )

    # draw volume
    color = rl.color_alpha(rl.WHITE, min(volume_hud_timer, 1.0))

    rl.draw_ring(
        (10 + volume_ring_radius, height // 2),
        volume_ring_radius - 3,
        volume_ring_radius,
        -240,
        60,
        32,
        color,
    )

    rl.draw_ring(
        (10 + volume_ring_radius, height // 2),
        volume_ring_radius - 6,
        volume_ring_radius,
        -240,
        -240 + volume / 100.0 * 300,
        32,
        color,
    )

    rl.draw_text(
        f"{volume:.0f}",
        10 + volume_ring_radius - rl.measure_text(f"{volume:.0f}", 20) // 2,
        height // 2 - 10,
        20,
        color,
    )

    if volume_hud_timer > 0:
        volume_hud_timer -= rl.get_frame_time()

    rl.end_drawing()

rl.unload_texture(background)
rl.unload_music_stream(music)

rl.close_audio_device()
rl.close_window()
