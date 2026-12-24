#!/bin/sh
# Records the 100x30 catalog preview, asciiverse/nrogue.cast
# (hub/RECORDING.md): the title, the village and the mine, a soldier played by
# asciiverse/drive.py. Every game is new, so record until one looks good.
# asciinema records a tmux pane (own socket, no status line, no user config)
# that drive.py reads and plays into. Needs asciinema 3 and tmux.
#   asciiverse/record-preview.sh build/nrogue [out.cast] [seconds]
set -eu
binary=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here/nrogue.cast}
seconds=${3:-51}
home=$(mktemp -d)
sock=avrec$$
trap 'tmux -L $sock kill-server 2>/dev/null; rm -rf "$home"' EXIT
mkdir "$home/bin" && cp "$binary" "$home/bin/nrogue"
cd "$home"  # nothing in the recording names a local path
export HOME="$home" XDG_STATE_HOME="$home/state" PATH="$home/bin:$PATH" \
  USER=player LOGNAME=player TERM=xterm-256color LANG=C.UTF-8
tmux -L "$sock" -f /dev/null new-session -d -s rec -x 100 -y 30 nrogue \; \
  set -g status off
(sleep 2.5
 for i in 1 2 3 4 5 6; do tmux -L "$sock" send-keys -t rec Enter; sleep 0.8; done
 python3 -I "$here/drive.py" "$sock" rec "$seconds" 0.1
 tmux -L "$sock" kill-server) &
asciinema rec --headless --overwrite -q --window-size 100x30 --idle-time-limit 2 \
  --capture-env "TERM,LANG" --title "NROGUE" \
  --command "tmux -L $sock attach -t rec" "$out" || true
wait || true
