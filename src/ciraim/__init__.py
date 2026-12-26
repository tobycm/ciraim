import math
from typing import Literal

import pyray as rl

from ciraim.beatmaps import load_beatmap
from ciraim.note import Note

width = 1280
height = 720

volume = 50

circle_radius = 300


approach_ms = 1000

print("Hello from ciraim!")


volume_ring_radius = 50

volume_hud_timer = 0.0
start_text_hud_timer = 3.0
fade_out_hud_timer = 2.0

rl.set_config_flags(rl.ConfigFlags.FLAG_WINDOW_HIGHDPI)
rl.init_window(width, height, "Ciraim")
rl.init_audio_device()

hitsound = rl.load_sound_alias(rl.load_sound("resources/sounds/soft-hitclap.wav"))
yay = rl.load_sound("resources/sounds/yay.mp3")
yay_played = False

rl.set_sound_volume(hitsound, volume / 100.0)
rl.set_sound_volume(yay, volume / 100.0)

songs = [
    "2626743 Ellisar - NOT ENOUGH",
    "1742920 Hoshimachi Suisei - TALALALALALALALALALALALAAAAA LALAAAAAAAAAAAAA",
]
current_song = 1
beatmap = load_beatmap(songs[current_song])

background_image = rl.load_image(beatmap.background_file)
blurred = False
background = rl.load_texture_from_image(background_image)
music = rl.load_music_stream(beatmap.music_file)
music.looping = False

rl.set_music_volume(music, volume / 100.0)

rl.set_exit_key(rl.KeyboardKey.KEY_EQUAL)


# max ar is 10
approach_ms = 1000 - beatmap.osu_file.ar * 50

hp = 1
init_add_hp = 99

combo = 0
best_combo = 0
combo_text_scale = 1.0

notes_hit = 0

combo_colours = [
    rl.Color(r, g, b, 255)
    for k, (r, g, b) in beatmap.osu_file.colours.items()
    if k.startswith("Combo")
]
combo_colour = 0

state: Literal["started", "playing", "paused", "dead", "finished"] = "started"


def load_notes(beatmap):
    notes = []

    combo_colour = 0

    for hit_object in beatmap.osu_file.hit_objects:
        notes.append(
            Note(
                hit_object,
                math.atan2(hit_object.pos.y - 192, hit_object.pos.x - 256)
                / math.pi
                * 180,
                combo_colour=combo_colour,
            )
        )
        if hit_object.new_combo:
            combo_colour = (combo_colour + 1) % len(combo_colours)

    return notes


all_notes = load_notes(beatmap)


while not rl.window_should_close():
    rl.update_music_stream(music)

    if not rl.is_music_stream_playing(music) and state == "playing":
        state = "finished"

    music_current_time = rl.get_music_time_played(music)

    now_ms = round(music_current_time * 1000)

    if rl.is_key_pressed(rl.KeyboardKey.KEY_SPACE):
        if state == "started":
            rl.play_music_stream(music)
            state = "playing"
        elif state == "playing":
            rl.pause_music_stream(music)
            state = "paused"
        elif state == "paused":
            rl.resume_music_stream(music)
            state = "playing"

    scroll = rl.get_mouse_wheel_move()
    if scroll != 0.0:
        volume += scroll
        volume = min(max(volume, 0), 100)
        rl.set_music_volume(music, volume / 100.0)
        rl.set_sound_volume(hitsound, volume / 100.0)
        rl.set_sound_volume(yay, volume / 100.0)

        volume_hud_timer = 2.5

    if state == "playing" and init_add_hp > 0:
        hp += 1
        init_add_hp -= 1

    # switching songs
    if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT) or rl.is_key_pressed(
        rl.KeyboardKey.KEY_RIGHT
    ):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT):
            current_song = (current_song - 1) % len(songs)
        elif rl.is_key_pressed(rl.KeyboardKey.KEY_RIGHT):
            current_song = (current_song + 1) % len(songs)
        beatmap = load_beatmap(songs[current_song])
        background_image = rl.load_image(beatmap.background_file)
        background = rl.load_texture_from_image(background_image)
        music = rl.load_music_stream(beatmap.music_file)
        music.looping = False
        rl.set_music_volume(music, volume / 100.0)
        all_notes = load_notes(beatmap)
        state = "started"
        start_text_hud_timer = 3.0
        fade_out_hud_timer = 2.0
        hp = 1
        yay_played = False
        init_add_hp = 99
        combo = 0
        best_combo = 0
        combo_colours = [
            rl.Color(r, g, b, 255)
            for k, (r, g, b) in beatmap.osu_file.colours.items()
            if k.startswith("Combo")
        ]
        combo_colour = 0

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

    # TODO: bop play circle to bpm

    # draw play circle
    mouse_angle_from_middle = (
        math.atan2(rl.get_mouse_y() - (height // 2), rl.get_mouse_x() - (width // 2))
        * 180
        / math.pi
    )

    if state == "started" or state == "playing":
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
            mouse_angle_from_middle - 15,
            mouse_angle_from_middle + 15,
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

    # filter notes in approach window
    notes = [
        note
        for note in all_notes
        if not note.judged
        and now_ms - 150 <= note.hit_object.start_time <= now_ms + approach_ms
    ]

    if len(notes) > 0 and init_add_hp > 0:
        hp += init_add_hp
        init_add_hp = 0

    # draw note
    for note in notes:
        if note.hit_object.start_time < now_ms:
            continue

        t = note.hit_object.start_time - now_ms
        r = t / approach_ms
        if r > 0.8:
            continue
        radius = circle_radius - r * circle_radius
        rl.draw_ring(
            (width // 2, height // 2),
            radius - 5,
            radius + 5,
            note.angle - 15,
            note.angle + 15,
            64,
            combo_colours[note.combo_colour],
        )

    # score on note hit
    for note in notes:
        if state != "playing":
            break

        # miss
        if now_ms > note.hit_object.start_time + 100 and not note.judged:
            combo = 0
            hp -= 5
            note.judged = True

        # check hit window
        if not (
            now_ms - 50 <= note.hit_object.start_time <= now_ms + 50 and not note.judged
        ):
            continue

        if abs((mouse_angle_from_middle - note.angle + 180) % 360 - 180) < 15:
            note.judged = True
            combo += 1
            if combo > best_combo:
                best_combo = combo
            hp += 1
            notes_hit += 1
            combo_text_scale = 2.0
            rl.play_sound(hitsound)

    if combo_text_scale > 1:
        combo_text_scale -= rl.get_frame_time()

    # hp bar
    hp = min(100, max(0, hp))

    if state == "playing" or state == "paused":
        rl.draw_text(
            f"{combo}",
            width // 2 - rl.measure_text(f"{combo}", round(20 * combo_text_scale)) // 2,
            height // 2 - round(24 * combo_text_scale) // 2,
            round(24 * combo_text_scale),
            rl.WHITE,
        )

        rl.draw_rectangle(10, 10, hp * 2, 20, rl.SKYBLUE)

        # rl.draw_text(f"Notes: {len(notes)}", 10, 40, 20, rl.WHITE)

        rl.draw_text(
            f"{music_current_time:.2f}",
            width // 2 - rl.measure_text(f"{music_current_time:.2f}", 20) // 2,
            height - 40,
            20,
            rl.WHITE,
        )

        # progress bar
        rl.draw_rectangle(
            0,
            height - 20,
            round(music_current_time / rl.get_music_time_length(music) * width),
            20,
            rl.WHITE,
        )

    if start_text_hud_timer > 0:
        rl.draw_text(
            "Press SPACE to start",
            width // 2 - rl.measure_text("Press SPACE to start", 32) // 2,
            10,
            32,
            rl.color_alpha(rl.WHITE, start_text_hud_timer / 3.0),
        )
        if state != "started":
            start_text_hud_timer -= rl.get_frame_time()

    if state == "finished":
        if fade_out_hud_timer < 1 and not blurred:
            blurred = True
            rl.image_resize(background_image, width // 4, height // 4)
            rl.image_blur_gaussian(background_image, 6)
            background = rl.load_texture_from_image(background_image)
            rl.set_texture_filter(background, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)

        fade_out_hud_timer -= rl.get_frame_time()

    if state == "finished" and fade_out_hud_timer <= 0:
        rl.draw_text(
            "Beatmap finished!",
            width // 2 - rl.measure_text("Beatmap finished!", 64) // 2,
            height // 2 - 128,
            64,
            rl.WHITE,
        )

        text = f"Hits: {notes_hit}/{len(all_notes)}"
        rl.draw_text(
            text,
            width // 2 - rl.measure_text(text, 20) // 2,
            height // 2 - 20,
            20,
            rl.WHITE,
        )
        text = f"Best Combo: {best_combo}"
        rl.draw_text(
            text,
            width // 2 - rl.measure_text(text, 20) // 2,
            height // 2 + 20,
            20,
            rl.WHITE,
        )
        if not yay_played:
            yay_played = True
            rl.play_sound(yay)

    rl.end_drawing()

rl.unload_texture(background)
rl.unload_music_stream(music)

rl.close_audio_device()
rl.close_window()
