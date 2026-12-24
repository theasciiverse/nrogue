#!/bin/sh
# Builds out/nrogue, the curses version, without CMake (whose Windows target
# is a GUI program). Used by asciiverse-release.yml and for local builds:
#   asciiverse/build.sh [version text]
# Alpine: fully static with ncurses. macOS: the system's ncurses. Windows
# (MSYS2, or CROSS=x86_64-w64-mingw32- with PDCURSES=<its folder>): static,
# with PDCurses.
set -eu
cd "$(dirname "$0")/.."
version=${1:-asciiverse}
CXX=${CXX:-${CROSS:-}c++}
flags="-std=c++17 -O2 -DRELEASE_BUILD"
libs=
exe=
case "${CROSS:-$(uname -s)}" in
  *mingw* | MINGW* | MSYS* | UCRT* | CLANG*)
    flags="$flags -Iasciiverse/windows ${PDCURSES:+-I$PDCURSES}"
    # MSYS2 keeps its curses.h in a folder of its own and builds the library
    # with these defines
    [ -n "${PDCURSES:-}" ] ||
      flags="$flags -I${MINGW_PREFIX:-}/include/pdcurses -DPDC_WIDE -DPDC_FORCE_UTF8"
    libs="${PDCURSES:+$PDCURSES/wincon/pdcurses.a}"
    libs="${libs:--lpdcurses_wincon} -static -lwinmm -lgdi32 -luser32"
    exe=.exe ;;
  Darwin) libs="-lncurses" ;;
  *)
    if [ -f /etc/alpine-release ]; then
      apk add --no-cache -q g++ ncurses-dev ncurses-static
      libs="-static -lncursesw"
    else
      libs="-lncursesw"
    fi ;;
esac
for d in components levels states subsystems extra core ai ai/types \
  dungeon-generators behaviour-tree behaviour-tree/tasks; do
  flags="$flags -Isrc/$d"
done
rm -rf out && mkdir -p out/obj
printf '#define BUILD_VERSION_TEXT "%s"\n' "$version" > out/obj/version-config.h
flags="-include out/obj/version-config.h $flags"
jobs=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)
find src -name '*.cpp' ! -name 'dev-console.cpp' ! -name 'logger.cpp' \
  ! -name 'map-level-test.cpp' ! -name 'embedded.cpp' | sort |
  xargs -P "$jobs" -I{} sh -c \
    '"$0" $1 -c "$2" -o "out/obj/$(echo "$2" | tr / _).o"' "$CXX" "$flags" {}
"$CXX" out/obj/*.o -o "out/nrogue$exe" $libs
"${CROSS:-}strip" "out/nrogue$exe"
rm -rf out/obj
ls -la out
