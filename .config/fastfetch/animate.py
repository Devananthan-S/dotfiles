#!/usr/bin/env python3
"""Minimal fastfetch paired with cool live ASCII animations."""

import argparse
import math
import os
import random
import re
import select
import subprocess
import sys
import termios
import time
import tty

RESET = "\033[0m"
DIM = "\033[2;37m"
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

CANVAS_W = 28
CANVAS_H = 13

# Wallust-friendly ANSI shading ramps (auto-follows terminal theme)
SHADE_RAMP = [
    "\033[2;34m",
    "\033[2;35m",
    "\033[0;35m",
    "\033[1;35m",
    "\033[0;36m",
    "\033[1;36m",
    "\033[1;37m",
]

STYLES = ["donut", "cube", "helix", "arch", "skull"]

# ---------------------------------------------------------------------------
# Fastfetch info loader
# ---------------------------------------------------------------------------

def get_fastfetch_lines():
    try:
        out = subprocess.check_output(
            ["fastfetch", "--logo", "none", "--pipe", "false"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return ["fastfetch not found"]
    lines = [l.rstrip("\r") for l in out.splitlines()]
    while lines and not ANSI_RE.sub("", lines[0]).strip():
        lines.pop(0)
    while lines and not ANSI_RE.sub("", lines[-1]).strip():
        lines.pop()
    shell_name = os.path.basename(os.environ.get("SHELL", "fish")) or "fish"
    return [l.replace("animate.py", shell_name) if "animate.py" in l else l for l in lines]


def blank_grid():
    return [[None for _ in range(CANVAS_W)] for _ in range(CANVAS_H)]


# ---------------------------------------------------------------------------
# Style 1: 3D shaded spinning torus (donut)
# ---------------------------------------------------------------------------

def render_donut(t):
    grid = blank_grid()
    zbuf = [[0.0 for _ in range(CANVAS_W)] for _ in range(CANVAS_H)]
    A = t * 1.4
    B = t * 0.75
    cosA, sinA = math.cos(A), math.sin(A)
    cosB, sinB = math.cos(B), math.sin(B)
    lum_chars = ".,-~:;=!*#$@"

    R1, R2, K2 = 1.0, 2.0, 5.2
    K1x = CANVAS_W * K2 * 0.36 / (R1 + R2)
    K1y = CANVAS_H * K2 * 0.42 / (R1 + R2)

    theta = 0.0
    while theta < 2.0 * math.pi:
        cost, sint = math.cos(theta), math.sin(theta)
        phi = 0.0
        while phi < 2.0 * math.pi:
            cosp, sinp = math.cos(phi), math.sin(phi)
            cx = R2 + R1 * cost
            cy = R1 * sint
            x = cx * (cosB * cosp + sinA * sinB * sinp) - cy * cosA * sinB
            y = cx * (sinB * cosp - sinA * cosB * sinp) + cy * cosA * cosB
            z = K2 + cosA * cx * sinp + cy * sinA
            ooz = 1.0 / z
            xp = int(CANVAS_W / 2 + K1x * ooz * x)
            yp = int(CANVAS_H / 2 - K1y * ooz * y)
            if 0 <= xp < CANVAS_W and 0 <= yp < CANVAS_H and ooz > zbuf[yp][xp]:
                L = (
                    cosp * cost * sinB
                    - cosA * cost * sinp
                    - sinA * sint
                    + cosB * (cosA * sint - cost * sinA * sinp)
                )
                if L > -0.2:
                    zbuf[yp][xp] = ooz
                    n = max(0.0, min(1.0, (L + 0.15) / 1.55))
                    ch = lum_chars[int(n * (len(lum_chars) - 1))]
                    col = SHADE_RAMP[int(n * (len(SHADE_RAMP) - 1))]
                    grid[yp][xp] = (col, ch)
            phi += 0.09
        theta += 0.16
    return grid


# ---------------------------------------------------------------------------
# Style 2: 3D shaded rotating cube
# ---------------------------------------------------------------------------

def render_cube(t):
    grid = blank_grid()
    zbuf = [[-1e9 for _ in range(CANVAS_W)] for _ in range(CANVAS_H)]
    ax = t * 1.1 + 0.55
    ay = t * 1.5 + 0.65
    az = t * 0.55 + 0.25
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    cz, sz = math.cos(az), math.sin(az)

    def rot(x, y, z):
        y1 = y * cx - z * sx
        z1 = y * sx + z * cx
        x2 = x * cy + z1 * sy
        z2 = -x * sy + z1 * cy
        x3 = x2 * cz - y1 * sz
        y3 = x2 * sz + y1 * cz
        return x3, y3, z2

    # Light direction (normalized)
    lx, ly, lz = -0.35, 0.5, -0.8
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln

    faces = [
        ((0, 0, -1), (1, 0, 0), (0, 1, 0), "@#"),
        ((0, 0, 1), (-1, 0, 0), (0, 1, 0), "*+"),
        ((1, 0, 0), (0, 0, 1), (0, 1, 0), "=%"),
        ((-1, 0, 0), (0, 0, -1), (0, 1, 0), ":~"),
        ((0, 1, 0), (1, 0, 0), (0, 0, -1), "$&"),
        ((0, -1, 0), (1, 0, 0), (0, 0, 1), ".-"),
    ]
    size = 0.95
    dist = 4.2
    steps = 18
    for normal, uaxis, vaxis, glyphs in faces:
        nx, ny, nz = rot(*normal)
        if nz >= 0.15:
            continue
        light = max(0.0, nx * lx + ny * ly + nz * lz)
        col_idx = min(len(SHADE_RAMP) - 1, max(0, int(light * len(SHADE_RAMP))))
        face_col = SHADE_RAMP[col_idx]
        for iu in range(steps + 1):
            u = (iu / steps) * 2.0 - 1.0
            for iv in range(steps + 1):
                v = (iv / steps) * 2.0 - 1.0
                edge = abs(u) > 0.91 or abs(v) > 0.91
                px = (normal[0] + u * uaxis[0] + v * vaxis[0]) * size
                py = (normal[1] + u * uaxis[1] + v * vaxis[1]) * size
                pz = (normal[2] + u * uaxis[2] + v * vaxis[2]) * size
                x, y, z = rot(px, py, pz)
                ooz = 1.0 / (z + dist)
                xp = int(CANVAS_W / 2 + x * ooz * 27.5)
                yp = int(CANVAS_H / 2 - y * ooz * 13.8)
                if 0 <= xp < CANVAS_W and 0 <= yp < CANVAS_H and ooz > zbuf[yp][xp]:
                    zbuf[yp][xp] = ooz
                    if edge:
                        ch = "+" if (abs(u) > 0.91 and abs(v) > 0.91) else ("#" if light > 0.4 else ":")
                        col = "\033[1;37m" if light > 0.45 else "\033[1;35m"
                    else:
                        ch = glyphs[0] if light > 0.45 else glyphs[1]
                        col = face_col
                    grid[yp][xp] = (col, ch)
    return grid


# ---------------------------------------------------------------------------
# Style 3: 3D rotating DNA double helix
# ---------------------------------------------------------------------------

def render_helix(t):
    grid = blank_grid()
    zbuf = [[-1e9 for _ in range(CANVAS_W)] for _ in range(CANVAS_H)]
    cx = CANVAS_W / 2.0
    amp = 9.0

    for y in range(CANVAS_H):
        angle = y * 0.55 - t * 3.0
        # Backbones
        x1 = cx + math.sin(angle) * amp
        z1 = math.cos(angle)
        x2 = cx + math.sin(angle + math.pi) * amp
        z2 = math.cos(angle + math.pi)

        # Rungs between the two strands
        steps = 22
        for i in range(1, steps):
            f = i / steps
            rx = int(round(x1 + (x2 - x1) * f))
            rz = z1 + (z2 - z1) * f
            if 0 <= rx < CANVAS_W and rz > zbuf[y][rx]:
                zbuf[y][rx] = rz - 0.1
                if rz > 0.3:
                    ch, col = "=", "\033[0;37m"
                elif rz > -0.3:
                    ch, col = "-", "\033[2;36m"
                else:
                    ch, col = "·", "\033[2;34m"
                grid[y][rx] = (col, ch)

        # Draw both strand nodes on top
        for sx, sz, tint in ((x1, z1, 0), (x2, z2, 1)):
            ix = int(round(sx))
            if 0 <= ix < CANVAS_W and sz >= zbuf[y][ix]:
                zbuf[y][ix] = sz + 0.2
                if sz > 0.45:
                    ch = "●"
                    col = "\033[1;35m" if tint == 0 else "\033[1;36m"
                elif sz > 0.0:
                    ch = "◉"
                    col = "\033[0;35m" if tint == 0 else "\033[0;36m"
                elif sz > -0.45:
                    ch = "o"
                    col = "\033[2;35m" if tint == 0 else "\033[2;34m"
                else:
                    ch = "·"
                    col = DIM
                grid[y][ix] = (col, ch)
    return grid


# ---------------------------------------------------------------------------
# Style 4: Shimmering Arch Linux emblem with subtle falling sparks
# ---------------------------------------------------------------------------

ARCH_ART = [
    "            /\\            ",
    "           /  \\           ",
    "          /    \\          ",
    "         /      \\         ",
    "        /   ,,   \\        ",
    "       /   |  |   \\       ",
    "      /_-''    ''-_\\      ",
    "     /              \\     ",
    "    /    .-\"\"\"\"-.    \\    ",
    "   /   .'        '.   \\   ",
    "  /.-''            ''-.\\  ",
]


def render_arch(t):
    grid = blank_grid()
    # Subtle drifting ambient dust
    rng = random.Random(42)
    for _ in range(18):
        px = rng.randrange(CANVAS_W)
        speed = rng.uniform(0.6, 1.8)
        py = int((rng.randrange(CANVAS_H) + t * speed) % CANVAS_H)
        ch = "·" if speed < 1.2 else "."
        grid[py][px] = ("\033[2;34m", ch)

    y_off = 1
    x_off = (CANVAS_W - len(ARCH_ART[0])) // 2
    wave = (t * 7.5) % (CANVAS_W + 14) - 7
    for r, row in enumerate(ARCH_ART):
        y = y_off + r
        for c, ch in enumerate(row):
            if ch == " ":
                continue
            x = x_off + c
            d = abs((c + r * 1.1) - wave)
            if d < 2.2:
                col = "\033[1;37m"
            elif d < 4.5:
                col = "\033[1;36m"
            elif d < 7.0:
                col = "\033[0;35m"
            else:
                col = "\033[0;36m" if (r < 6) else "\033[2;35m"
            if 0 <= x < CANVAS_W and 0 <= y < CANVAS_H:
                grid[y][x] = (col, ch)
    return grid


# ---------------------------------------------------------------------------
# Style 5: Smoky ASCII skull with rising wisps & glowing eyes
# ---------------------------------------------------------------------------

SKULL = [
    "    .-''''''-.    ",
    "  .'          '.  ",
    " /   @@    @@   \\ ",
    "|   @@@@  @@@@   |",
    "|       /\\       |",
    " \\    ._/\\_.    / ",
    "  '.  | || |  .'  ",
    "    '.'----'.'    ",
    "      '----'      ",
]

SPARKLES = [
    (2, 2, 0.0, "·+*+·"),
    (25, 1, 1.4, "·+*+·"),
    (1, 7, 2.7, " ·+*·"),
    (26, 6, 4.1, "·+*+·"),
    (3, 11, 5.0, " ·+· "),
    (24, 10, 0.8, "·+*· "),
    (13, 0, 3.3, " ·+· "),
    (7, 1, 2.0, " ·*· "),
    (20, 2, 4.7, " ·+· "),
]

SMOKE_STREAMS = [
    (5.0, 9.0, 0.55, 1.4, 0.55, 0.0),
    (22.0, 9.0, 0.50, 1.3, 0.60, 1.8),
    (9.0, 3.2, 0.62, 1.5, 0.70, 0.9),
    (18.0, 3.2, 0.58, 1.4, 0.65, 3.1),
    (13.5, 3.0, 0.45, 1.8, 0.50, 2.2),
]


def render_skull(t):
    grid = blank_grid()
    for base_x, start_y, speed, amp, freq, phase in SMOKE_STREAMS:
        for i in range(10):
            age = (t * speed + i * 0.45 + phase) % 4.5
            y = int(round(start_y - age * 1.9))
            if not (0 <= y < CANVAS_H):
                continue
            x = int(round(base_x + math.sin(y * freq + t * 2.2 + phase) * amp))
            if not (0 <= x < CANVAS_W):
                continue
            life = age / 4.5
            if life < 0.35:
                ch = "~" if (int(t * 4 + i) % 2 == 0) else "^"
                col = "\033[0;35m"
            elif life < 0.7:
                ch = ":" if (int(t * 3 + i) % 2 == 0) else "~"
                col = "\033[2;35m"
            else:
                ch = "."
                col = DIM
            grid[y][x] = (col, ch)

    spark_colors = ["\033[2;35m", "\033[0;36m", "\033[1;37m", "\033[0;35m"]
    for sx, sy, phase, glyphs in SPARKLES:
        ch = glyphs[int((t * 3.0 + phase) % len(glyphs))]
        if ch != " " and 0 <= sy < CANVAS_H and 0 <= sx < CANVAS_W:
            grid[sy][sx] = (spark_colors[int((t * 2.0 + phase) % len(spark_colors))], ch)

    eye_colors = ["\033[2;35m", "\033[0;35m", "\033[1;35m", "\033[1;95m", "\033[1;37m", "\033[1;95m", "\033[1;35m", "\033[0;35m"]
    eye_col = eye_colors[int(t * 4.5) % len(eye_colors)]
    for r, row in enumerate(SKULL):
        y = 3 + r
        for c, ch in enumerate(row):
            if ch == " ":
                continue
            x = 5 + c
            if 0 <= y < CANVAS_H and 0 <= x < CANVAS_W:
                if ch == "@":
                    grid[y][x] = (eye_col, "▓" if math.sin(t * 3.2) > 0.25 else "▒")
                elif ch in ".-'":
                    grid[y][x] = ("\033[0;37m", ch)
                else:
                    grid[y][x] = ("\033[1;37m", ch)
    return grid


RENDERERS = {
    "donut": render_donut,
    "cube": render_cube,
    "helix": render_helix,
    "arch": render_arch,
    "skull": render_skull,
}


def compose_frame(style, t, info_lines, start_pad, show_hint=False):
    grid = RENDERERS[style](t)
    total_h = max(CANVAS_H, len(info_lines) + start_pad)
    out = []
    for y in range(total_h):
        if y < CANVAS_H:
            parts = []
            prev_col = None
            for x in range(CANVAS_W):
                cell = grid[y][x]
                if cell is None:
                    parts.append(" ")
                else:
                    col, ch = cell
                    if col != prev_col:
                        parts.append(col)
                        prev_col = col
                    parts.append(ch)
            if prev_col is not None:
                parts.append(RESET)
            left = "".join(parts)
        else:
            left = " " * CANVAS_W

        info_idx = y - start_pad
        right = info_lines[info_idx] if 0 <= info_idx < len(info_lines) else ""
        out.append(f" {left}   {right}")
    if show_hint:
        label = f"{style}"
        hint = f"{label:^10}  tab: next · q: quit"
        out.append(f" {DIM}{hint}{RESET}")
    return out


def main():
    parser = argparse.ArgumentParser(description="Animated ASCII art + minimal fastfetch")
    parser.add_argument(
        "--style",
        choices=STYLES + ["random"],
        default="donut",
        help="Animation style (default: donut)",
    )
    parser.add_argument("--once", action="store_true", help="Render one frame and exit")
    parser.add_argument("--frames", type=int, default=0, help="Play N frames then exit (0 = loop)")
    parser.add_argument("--fps", type=float, default=16.0, help="Animation FPS (default: 16)")
    args = parser.parse_args()

    style = random.choice(STYLES) if args.style == "random" else args.style
    info_lines = get_fastfetch_lines()
    start_pad = max(0, (CANVAS_H - len(info_lines)) // 2)

    if args.once or not sys.stdout.isatty():
        print("\n".join(compose_frame(style, 1.1, info_lines, start_pad, show_hint=False)))
        return

    delay = 1.0 / max(args.fps, 1.0)
    use_raw = sys.stdin.isatty()
    old_tty = termios.tcgetattr(sys.stdin.fileno()) if use_raw else None
    drawn_lines = 0
    show_hint = use_raw and args.frames == 0

    try:
        if use_raw:
            tty.setcbreak(sys.stdin.fileno())
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()

        frame = 0
        t0 = time.monotonic()
        while True:
            t = time.monotonic() - t0
            lines = compose_frame(style, t, info_lines, start_pad, show_hint=show_hint)
            if drawn_lines > 0:
                sys.stdout.write(f"\033[{drawn_lines}A")
            sys.stdout.write("".join(f"\r{line}\033[K\n" for line in lines))
            sys.stdout.flush()
            drawn_lines = len(lines)

            frame += 1
            if args.frames > 0 and frame >= args.frames:
                break

            if use_raw:
                r, _, _ = select.select([sys.stdin], [], [], delay)
                if r:
                    ch = sys.stdin.read(1)
                    if ch in ("\t", " ", "n", "N"):
                        style = STYLES[(STYLES.index(style) + 1) % len(STYLES)]
                    elif ch in ("p", "P"):
                        style = STYLES[(STYLES.index(style) - 1) % len(STYLES)]
                    else:
                        break
            else:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        # Redraw final frame without hint so prompt sits cleanly underneath
        if show_hint and drawn_lines > 0:
            lines = compose_frame(style, time.monotonic() - t0, info_lines, start_pad, show_hint=False)
            sys.stdout.write(f"\033[{drawn_lines}A")
            sys.stdout.write("".join(f"\r{line}\033[K\n" for line in lines))
            sys.stdout.write("\r\033[K")
        if old_tty is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_tty)
        sys.stdout.write("\033[?25h" + RESET)
        sys.stdout.flush()


if __name__ == "__main__":
    main()
