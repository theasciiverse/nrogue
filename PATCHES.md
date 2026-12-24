# Changes from upstream

This is the Asciiverse packaging of
[NROGUE](https://github.com/xterminal86/nrogue) by xterminal86, a roguelike in
C++17 (MIT, `LICENSE`), in its curses version. Upstream is the `upstream`
remote; its numbered versions stop at `v0.3-pre-alpha`, so this build is
`master` at ffa4d24 (November 13, 2026). The `asciiverse` branch carries the
changes below, so that updates merge easily.

## The game

Rules, monsters, maps and texts are upstream's. The game has no ending yet
(the note on the sixteenth floor says so) and no way to load a saved game.

## Code

- **Three memory errors**, found with AddressSanitizer in played games:
  the path search kept a reference into a list that grew underneath it and read
  the map before checking its bounds (`src/extra/pathfinder.cpp`, in every
  village); a trigger was used after it was deleted
  (`src/subsystems/map.cpp`, on the last floor of the caves); rivers were
  drawn outside the map (`src/levels/map-level-caves.cpp`).
- **Colors** (`src/subsystems/printer.cpp`): the game redefined the terminal's
  palette, which many terminals ignore and others keep after the game. Every
  color now goes to the nearest of the fixed 256, and running out of color
  pairs starts over instead of losing colors. Black and white on macOS and
  Windows is gone with it.
- **No spinning** (`src/states/gamestate.cpp`, `src/extra/util.cpp`): waiting
  for a key and pauses kept a processor busy; both sleep now.
- **Keys**: both kinds of Enter and Backspace, and the keypad with PDCurses. A
  resized terminal is drawn again.
- **"Save and exit" is gone** (`src/states/main-state.cpp`): it wrote a file
  that nothing can load and ended the game. `S` now says that there is no
  saving; `Q` asks before it quits, as before.
- **State folder and session log** (`src/extra/session.cpp`, new): the
  obituary goes to `$XDG_STATE_HOME/nrogue` (default `~/.local/state/nrogue`;
  Windows `%LOCALAPPDATA%\nrogue`). `config.txt` is optional and read from
  there or from beside the program. `LOG_LEVEL=info nrogue 2>nrogue.log` has
  the game's messages; `debug` adds keys and screens.
- One line of the developer console, which isn't in the build, is removed.

## Packaging

- `src/extra/util.h`: includes `<iterator>`, `<limits>` and `<sstream>`, which
  it uses and clang's library does not bring in by accident.
- `asciiverse/build.sh`, `asciiverse/windows/ncurses.h` (new): build the curses
  version without CMake, without the embedded SDL tilesets, with PDCurses on
  Windows.
- Upstream's workflows are removed on this branch: they build and publish the
  SDL version.
- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux
  (static), macOS and Windows, on x86-64 and ARM64, plus SHA256SUMS, on a
  `*-av.*` tag. The tilesets in `resources/` are not in the archives.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py` (new):
  hub's smoke test against this repo's own release, for the time before the
  title is in the public catalog.
- `asciiverse/record-preview.sh`, `asciiverse/drive.py` (new): the catalog
  preview, and a player for testing.
- `asciiverse/nrogue.toml`, `.md`, `.cast` (new): the catalog manifest, store
  page and preview.
- `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` (new): notes.
