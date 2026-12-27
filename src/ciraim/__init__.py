import pyray as rl

from ciraim.beatmaps import import_beatmap, search_beatmap
from ciraim.gui.beatmap import BeatmapHUD
from ciraim.gui.combo import ComboHUD
from ciraim.gui.hp import HPHUD
from ciraim.gui.progress import ProgressHUD
from ciraim.gui.start import StartHUD
from ciraim.gui.volume import VolumeHUD
from ciraim.note import Note

# width = 1280
# height = 720

# benched with Centipede Knife Party 6361 notes

print("Hello from ciraim!")

fade_out_hud_timer = 2.0

rl.set_config_flags(rl.ConfigFlags.FLAG_WINDOW_HIGHDPI)
rl.init_window(1280, 720, "Ciraim")
rl.init_audio_device()

hitsound = rl.load_sound_alias(rl.load_sound("resources/sounds/soft-hitclap.wav"))
yay = rl.load_sound("resources/sounds/yay.mp3")
yay_played = False

songs = search_beatmap()
current_song = 0

rl.set_exit_key(rl.KeyboardKey.KEY_EQUAL)

volume_hud = VolumeHUD([], [hitsound, yay], 50)

hp_hud = HPHUD()

combo_hud = ComboHUD()

beatmap_hud = BeatmapHUD.load_song(songs[current_song])
volume_hud.musics.append(beatmap_hud.music)

progress_hud = ProgressHUD(beatmap_hud.music)

start_hud = StartHUD()

# max ar is 10

volume_hud.update()


while not rl.window_should_close():
    rl.begin_drawing()

    rl.draw_rectangle(0, 0, rl.get_screen_width(), rl.get_screen_height(), rl.BLACK)

    now = rl.get_music_time_played(beatmap_hud.music)

    now_ms = round(now * 1000)

    scroll = rl.get_mouse_wheel_move()
    if scroll != 0.0:
        volume_hud.add(scroll)

    if rl.is_file_dropped():
        dropped = rl.load_dropped_files()
        for i in range(dropped.count):
            path: str = rl.ffi.string(dropped.paths[i]).decode()
            if not path.endswith(".osz") and not path.endswith(".zip"):
                continue
            print("Dropped:", path)
            import_beatmap(path)
        songs = search_beatmap()

        rl.unload_dropped_files(dropped)

    # switching songs
    if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT) or rl.is_key_pressed(
        rl.KeyboardKey.KEY_RIGHT
    ):
        if rl.is_key_pressed(rl.KeyboardKey.KEY_LEFT):
            current_song = (current_song - 1) % len(songs)
        elif rl.is_key_pressed(rl.KeyboardKey.KEY_RIGHT):
            current_song = (current_song + 1) % len(songs)

        volume_hud.musics.remove(beatmap_hud.music)
        beatmap_hud.unload()

        beatmap_hud = BeatmapHUD.load_song(songs[current_song])
        volume_hud.musics.append(beatmap_hud.music)

        hp_hud = HPHUD()

        combo_hud = ComboHUD()

        progress_hud = ProgressHUD(beatmap_hud.music)

        start_hud = StartHUD()

        volume_hud.update()

        yay_played = False

        fade_out_hud_timer = 2.0

    # draw background
    beatmap_hud.draw()

    # TODO: bop play circle to bpm

    volume_hud.draw()

    # filter notes in approach window

    notes: list[Note] = []

    if beatmap_hud.state == "started" or beatmap_hud.state == "playing":
        notes = [
            note
            for note in beatmap_hud.all_notes
            if not note.judged
            and now_ms - 150
            <= note.hit_object.start_time
            <= now_ms + beatmap_hud.approach_ms
        ]

        beatmap_hud.draw_notes(notes)
        beatmap_hud.draw_play_circle()

    # score on note hit
    for note in notes:
        if beatmap_hud.state != "playing":
            break

        # miss
        if now_ms > note.hit_object.start_time + 100 and not note.judged:
            combo_hud.break_combo()
            hp_hud.add(-5)
            note.judged = True

        # check hit window
        if not (
            now_ms - 50 <= note.hit_object.start_time <= now_ms + 50 and not note.judged
        ):
            continue

        if abs((beatmap_hud.mouse_angle() - note.angle + 180) % 360 - 180) < 15:
            note.judged = True
            hp_hud.add(1)
            combo_hud.note_hit()
            rl.play_sound(hitsound)

    # hp bar
    if beatmap_hud.state == "playing" or beatmap_hud.state == "paused":
        combo_hud.draw()
        hp_hud.draw()

        # progress bar
        progress_hud.draw()

    start_hud.draw()
    if beatmap_hud.state != "started":
        start_hud.started = True

    if beatmap_hud.state == "finished":
        fade_out_hud_timer -= rl.get_frame_time()

    if fade_out_hud_timer < 1.0 and not beatmap_hud.background_blurred:
        rl.unload_texture(beatmap_hud.background)
        beatmap_hud.background = rl.load_texture_from_image(
            beatmap_hud.blurred_background_image
        )
        rl.set_texture_filter(
            beatmap_hud.background, rl.TextureFilter.TEXTURE_FILTER_BILINEAR
        )
        beatmap_hud.background_blurred = True

    if fade_out_hud_timer <= 0:
        rl.draw_text(
            "Beatmap finished!",
            rl.get_screen_width() // 2 - rl.measure_text("Beatmap finished!", 64) // 2,
            rl.get_screen_height() // 2 - 128,
            64,
            rl.WHITE,
        )

        text = f"Hits: {combo_hud.notes_hit}/{len(beatmap_hud.all_notes)}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 - 20,
            20,
            rl.WHITE,
        )
        text = f"Best Combo: {combo_hud.best_combo}"
        rl.draw_text(
            text,
            rl.get_screen_width() // 2 - rl.measure_text(text, 20) // 2,
            rl.get_screen_height() // 2 + 20,
            20,
            rl.WHITE,
        )
        if not yay_played:
            yay_played = True
            rl.play_sound(yay)

    rl.end_drawing()

beatmap_hud.unload()
rl.unload_sound(yay)
rl.unload_sound_alias(hitsound)

rl.close_audio_device()
rl.close_window()
