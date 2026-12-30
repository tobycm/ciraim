<p align="center">
  <img width="400" alt="ciraim logo" src="resources/ciraim logo.png">
</p>

# ciraim - an interesting rhythm game

## How to play

On Linux / MacOS:

```sh
chmod +x play-on-linux-macos.sh
./play-on-linux-macos.sh
```

Or double click `play-on-linux-macos.sh`

On Windows:

```sh
./play-on-windows.bat
```

or you can double click `play-on-windows.bat` too

Press `=` to quit, `F11` or `-` for full screen, `F1` or `~` to show debug info. Scroll to change volume.

## Importing beatmaps

You can drag and drop .osz or .zip (osu! beatmap) files into the game to import them.

## Caveats

The game won't load if you don't have any beatmaps in `resources/beatmaps/`, so add something there first!

## Development

Do the same steps as running the game, then you should have all libraries installed from the script. From there, you can use your preferred editor of choice. I use VS Code with [ty and ruff](https://marketplace.visualstudio.com/items?itemName=tobycm.toby-python-pack) extension.