# NROGUE (Asciiverse packaging)

xterminal86's roguelike (C++17, curses version, MIT), packaged for the
Asciiverse catalog (id `nrogue`, kind `game`, genre `roguelike`). Not our code:
keep our changes small and separate, and list every one in PATCHES.md.

- `upstream` is github.com/xterminal86/nrogue (branch `master`); ours is branch
  `asciiverse`, `origin` github.com/theasciiverse/nrogue. Never push
  upstream's tags.
- Build: `sh asciiverse/build.sh` makes `out/nrogue`. Windows from Linux:
  `CROSS=x86_64-w64-mingw32- PDCURSES=<PDCurses folder> sh asciiverse/build.sh`.
  For AddressSanitizer use CMake: `cmake -S . -B <dir> -DCMAKE_BUILD_TYPE=Release
  -DCMAKE_CXX_FLAGS="-O1 -g1 -fsanitize=address,undefined"`.
- Release: tag `v0.3+<date of upstream's commit>-av.<n>` and push it.
- State is in `$XDG_STATE_HOME/nrogue`. Scripted runs set a scratch `HOME` and
  `XDG_STATE_HOME` in the same command.
- `asciiverse/drive.py` plays by itself, for testing and for
  `asciiverse/record-preview.sh out/nrogue`.
- Catalog drafts: `asciiverse/nrogue.toml` and `.md`, copied to hub.
