"""Plays NROGUE by itself, for the preview and for testing.

    python3 -I drive.py <tmux socket> <session> [seconds] [seconds a step]

It hurries through the village until it knows where the mine is.

Reads the screen, walks to the stairs down (or to the nearest place it has not
seen), and fights what stands in the way.
"""
import random
import re
import subprocess
import sys
import time

SOCK, SESS = sys.argv[1:3]
LENGTH = float(sys.argv[3]) if len(sys.argv) > 3 else 45
STEP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
WAYS = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}
SOLID = set("#T~|^&}{=")


def tmux(*args):
    return subprocess.run(["tmux", "-L", SOCK, *args], capture_output=True,
                          text=True).stdout


def key(*keys):
    tmux("send-keys", "-t", SESS, *keys)


def screen():
    pos = tmux("display", "-p", "-t", SESS, "#{pane_width} #{pane_height}").split()
    w, h = int(pos[0]), int(pos[1])
    rows = tmux("capture-pane", "-p", "-t", SESS).split("\n")[:h]
    return [r.ljust(w) for r in rows], w, h


def moved(old, new, way, w, h):
    """Did the view scroll the way I went?  (The camera follows the player.)"""
    dx, dy = WAYS[way]
    go = stay = 0
    for y in range(3, h - 7):
        for x in range(3, w - 3):
            c = old[y][x]
            if c in "#+T~>":
                go += new[y - dy][x - dx] == c
                stay += new[y][x] == c
    return go > stay


def step(grid, me, bad, goals, looked, hint, w, h, blank=False):
    """First step to the nearest goal; else to a near edge of the known, rather
    one in the direction the game's compass gives."""
    came, line, edges = {me: (None, None, 0)}, [me], []
    hx = ("E" in hint) - ("W" in hint)
    hy = ("S" in hint) - ("N" in hint)

    def back(at):
        while came[at][0] != me:
            at = came[at][0]
        return came[at][1]

    for at in line:
        if at != me and at in goals:
            return back(at), at
        for way, (dx, dy) in WAYS.items():
            x, y = at[0] + dx, at[1] + dy
            if (x, y) in came or not (0 <= x < w and 1 <= y < h - 4) or (x, y) in bad:
                continue
            if (grid[y][x] == " " and not blank) or x in (0, w - 1) or y in (1, h - 5):
                if at != me and at not in looked:
                    gain = hx * (at[0] - me[0]) + hy * (at[1] - me[1])
                    edges.append((came[at][2] - 1.5 * gain, at))
                continue
            if grid[y][x] in SOLID:
                continue
            came[(x, y)] = (at, way, came[at][2] + 1)
            line.append((x, y))
    if not edges:
        return None, None
    best = min(edges)[1]
    return back(best), best


begin, depth, floors = time.time(), "", []
at, seen, walls, went, before, target = (0, 0), set(), {}, None, None, None
while time.time() - begin < LENGTH:
    grid, w, h = screen()
    text = "\n".join(grid)
    if not text.strip():
        break
    name = re.search(r"([A-Z][a-z'][\w' ]*|)$", grid[0].rstrip())[1]
    if "Press 'Enter' to continue" in text or "Level Up" in text or "evel up" in text:
        key("Enter")
        time.sleep(max(STEP, 0.2))
        continue
    if "You are dead" in text or "R.I.P" in text or "obituary" in text.lower():
        break
    if name and name != depth:
        depth = name
        floors.append(name)
        at, seen, walls, went, target = (0, 0), set(), {}, None, None
    spots = [(x, y) for y in range(1, h - 4) for x in range(w) if grid[y][x] == "@"]
    if not spots:
        key("Enter")
        time.sleep(0.2)
        continue
    me = (w // 2, h // 2)  # the camera keeps the player in the middle
    if went and before:
        dx, dy = WAYS[went]
        if moved(before, grid, went, w, h):
            at = (at[0] + dx, at[1] + dy)
        else:
            hit = (at[0] + dx, at[1] + dy)
            walls[hit] = walls.get(hit, 0) + 1
    seen.add(at)
    here = lambda cells: {(x - at[0] + me[0], y - at[1] + me[1]) for x, y in cells}
    foe = [k for k, (dx, dy) in WAYS.items()
           if grid[me[1] + dy][me[0] + dx].isalpha() and grid[me[1] + dy][me[0] + dx] != "T"
           and walls.get((at[0] + dx, at[1] + dy), 0) < 12]
    stairs = {(x, y) for y in range(1, h - 4) for x in range(w)
              if grid[y][x] == ">" and x > 1}
    hint = re.search(r"^.>([NSEW]{1,2})", grid[-3], re.M)
    if foe:
        way = foe[0]
    else:
        # stairs first, then the place picked before, so as not to dither
        goals = stairs or (here([target]) if target and target not in seen else set())
        way, spot = step(grid, me, here(c for c, n in walls.items() if n > 2), goals,
                         here(seen), hint[1] if hint else "SE" if "Village" in name else "",
                         w, h)  # the mine is southeast of every village
        if stairs and spot not in stairs:  # some floors are drawn as blanks
            way, spot = step(grid, me, here(c for c, n in walls.items() if n > 2),
                             stairs, here(seen), "", w, h, True)
        target = spot and (spot[0] - me[0] + at[0], spot[1] - me[1] + at[1])
    way = way or random.choice(list(WAYS))
    key(way)
    dx, dy = WAYS[way]
    if (me[0] + dx, me[1] + dy) in stairs:
        time.sleep(STEP)
        key(">")
        went = None
    else:
        went = way
    before = grid
    time.sleep(STEP if hint or "Village" not in name else 0.02)
print(" / ".join(floors), "|", grid[-3].strip(), file=sys.stderr)
