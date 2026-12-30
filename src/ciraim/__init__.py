import threading

from ciraim.rpc import discord_rpc_worker

# width = 1280
# height = 720

# benched with Centipede Knife Party 6361 notes


DISCORD_CLIENT_ID = "1586601173174194239"

rpc_thread = threading.Thread(
    target=discord_rpc_worker, args=(DISCORD_CLIENT_ID,), daemon=True
)
rpc_thread.start()


global high_dpi
high_dpi = False


def run() -> bool:
    global high_dpi

    import pathlib
    import random

    import pyray as rl

    from ciraim.beatmaps import BeatmapsManager
    from ciraim.context import AppContext
    from ciraim.gui.volume import VolumeHUD
    from ciraim.screens.song_select import SongSelectScreen
    from ciraim.screens.start import StartScreen
    from ciraim.settings import Settings
    from ciraim.utils import centipede, safe_path

    print("Hello from ciraim!")

    rl.set_config_flags(
        rl.ConfigFlags.FLAG_WINDOW_RESIZABLE | rl.ConfigFlags.FLAG_WINDOW_UNDECORATED
    )

    if high_dpi:
        rl.set_config_flags(
            rl.ConfigFlags.FLAG_WINDOW_RESIZABLE
            | rl.ConfigFlags.FLAG_WINDOW_UNDECORATED
            | rl.ConfigFlags.FLAG_WINDOW_HIGHDPI
        )

    rl.init_window(1280, 720, "Ciraim")
    rl.set_target_fps(480)

    rl.init_audio_device()

    rl.set_exit_key(rl.KeyboardKey.KEY_EQUAL)

    beatmaps_manager = BeatmapsManager()

    random_song = random.choice(
        [song for song in beatmaps_manager.search_beatmaps() if song != centipede]
    )

    beatmap = beatmaps_manager.load_beatmap(random_song)
    music = rl.load_music_stream(beatmap.music)

    start_screen = StartScreen.create(beatmap)
    start_screen.starting_music_timer = 2.0

    settings_file = pathlib.Path("ciraim-settings.json")

    ctx = AppContext(
        beatmap=beatmap,
        music=music,
        volume_hud=VolumeHUD([music], [], 25.0),
        beatmaps_manager=beatmaps_manager,
        screen=start_screen,
        settings=Settings.load(settings_file),
    )

    print("Settings loaded successfully from", safe_path(settings_file))

    ctx.screen.on_enter(ctx)

    ctx.volume_hud.update(ctx.settings.volume)

    draw_debug = False

    cursor = rl.load_texture(
        safe_path(pathlib.Path("resources") / "images" / "cursor.png")
    )

    rl.hide_cursor()

    print(high_dpi)

    print("High DPI Status:", rl.is_window_state(rl.ConfigFlags.FLAG_WINDOW_HIGHDPI))

    while not rl.window_should_close() and not ctx.quit:
        ctx.scroll_consumed = False
        ctx.update()

        if not ctx.volume_hud._saved and ctx.volume_hud._save_timer <= 0:
            ctx.settings.save(settings_file)
            ctx.volume_hud._saved = True

        if not ctx.scroll_consumed and (scroll := rl.get_mouse_wheel_move()) != 0.0:
            ctx.settings.volume = min(100, max(0, ctx.settings.volume + scroll))
            ctx.volume_hud.update(ctx.settings.volume)
            ctx.volume_hud.reset_animation_timer()
            ctx.volume_hud.reset_save_debounce()

        # f11 for toggle fullscreen (chromebooks doesnt have f11)
        if rl.is_key_pressed(rl.KeyboardKey.KEY_F11) or rl.is_key_pressed(
            rl.KeyboardKey.KEY_MINUS
        ):
            rl.toggle_borderless_windowed()
            rl.set_window_state(rl.ConfigFlags.FLAG_WINDOW_UNDECORATED)
            print(f"Window size: {rl.get_screen_width()}x{rl.get_screen_height()}")

            if isinstance(ctx.screen, SongSelectScreen):
                ctx.screen.scroll_offset = 0.0

        if rl.is_key_pressed(rl.KeyboardKey.KEY_F10) or rl.is_key_pressed(
            rl.KeyboardKey.KEY_LEFT_BRACKET
        ):
            high_dpi = not high_dpi

            ctx.screen.on_exit(ctx)

            rl.unload_music_stream(ctx.music)
            rl.unload_texture(cursor)

            rl.close_audio_device()
            rl.close_window()

            return True

        # if rl.is_key_pressed(rl.KeyboardKey.KEY_RIGHT_BRACKET):
        #     current_fps = (current_fps + 1) % len(fpses)
        #     rl.set_target_fps(fpses[current_fps])

        if rl.is_key_pressed(rl.KeyboardKey.KEY_F1) or rl.is_key_pressed(
            rl.KeyboardKey.KEY_GRAVE
        ):
            draw_debug = not draw_debug

        if rl.is_file_dropped():
            new_maps = False

            dropped = rl.load_dropped_files()
            for i in range(dropped.count):
                path: str = rl.ffi.string(dropped.paths[i]).decode()
                if not path.endswith(".osz") and not path.endswith(".zip"):
                    continue
                print("Dropped:", path)

                ctx.beatmaps_manager.import_beatmap(path)
                new_maps = True

            if new_maps:
                ctx.beatmaps_manager.search_beatmaps()
                if isinstance(ctx.screen, SongSelectScreen):
                    ctx.switch_to_song_select(ctx.beatmap)

            rl.unload_dropped_files(dropped)

        rl.begin_drawing()

        rl.clear_background(rl.BLACK)

        ctx.draw()

        # rl.draw_circle_v(rl.get_mouse_position(), 6, rl.color_alpha(rl.LIME, 0.5))

        rl.draw_texture(
            cursor,
            rl.get_mouse_x() - cursor.width // 2,
            rl.get_mouse_y() - cursor.height // 2,
            rl.WHITE,
        )

        # TODO: bop play circle to bpm

        if draw_debug:
            rl.draw_text("Debug", 10, rl.get_screen_height() - 30, 20, rl.GREEN)
            rl.draw_fps(100, rl.get_screen_height() - 30)
            rl.draw_text(
                f"{(rl.get_frame_time() * 1000):.2f} ms",
                250,
                rl.get_screen_height() - 30,
                20,
                rl.GREEN,
            )
            rl.draw_text(
                f"{rl.get_screen_width()}x{rl.get_screen_height()}",
                350,
                rl.get_screen_height() - 30,
                20,
                rl.GREEN,
            )
            rl.draw_text(
                f"{ctx.music_time:.2f} s",
                500,
                rl.get_screen_height() - 30,
                20,
                rl.GREEN,
            )

            if high_dpi:
                rl.draw_text("High DPI", 650, rl.get_screen_height() - 30, 20, rl.GREEN)

        rl.end_drawing()

    ctx.screen.on_exit(ctx)

    rl.unload_music_stream(ctx.music)
    rl.unload_texture(cursor)

    rl.close_audio_device()
    rl.close_window()

    return False


def main():
    while run():
        pass
