"""New Year 2027 banner: firework -> HAPPY NEW YEAR -> firework -> 2027 -> beagle -> doodle (party hats).
Firework tips twinkle with the dogs' leg poses. (Claude, 2026-12-27)"""
import math, sys
from PIL import Image
from curtain_lib import *

GOLD, CYAN, MAGENTA, PINK = (255, 190, 0), (0, 220, 255), (255, 0, 200), (255, 60, 160)
DIM_ORANGE, DIM_WHITE = code_rgb(8, 15, 9), code_rgb(0, 0, 10)

def firework(ray, tip, sparkle, width=13):
    """Two poses of a round-looking burst (cells are 1.5x wide, so x offsets are divided by 1.5)."""
    out = []
    cx, cy = width // 2, 8
    for pose in (0, 1):
        g = [[BLACK] * 20 for _ in range(width)]           # column-major
        def put(x, y, c):
            if 0 <= x < width and 0 <= y < 20: g[x][y] = c
        put(cx, cy, WHITE)
        for k in range(8):
            a = k * math.pi / 4 + (math.pi / 8 if pose else 0) * 0   # rays stay put
            for r, col in ((2, ray), (4, ray), (6, ray), (8, tip if pose == 0 else sparkle)):
                put(round(cx + r * math.cos(a) / 1.5), round(cy - r * math.sin(a)), col)
        if pose == 1:                                       # twinkles between the rays
            for k in range(8):
                a = k * math.pi / 4 + math.pi / 8
                put(round(cx + 6.5 * math.cos(a) / 1.5), round(cy - 6.5 * math.sin(a)), sparkle)
        for y in range(cy + 9, 20, 2):                      # dim rocket trail below
            put(cx, y, DIM_ORANGE)
        out.append(g)
    return out

def party_beagle():
    t = list(BEAGLE_TOP)
    t[4] = "...P............"
    t[5] = "...Y............"
    t[6] = "..BYB..........W"
    t[7] = ".YBYBY.........W"
    d = beagle(t); d["pal"] = {**d["pal"], "P": PINK, "Y": YELLOW, "B": BLUE}
    return d

def party_doodle():
    t = list(DOODLE_TOP)
    t[0] = "....P..............A"
    t[1] = "...BYB............AO"
    t[2] = "..YBYBY..........OO."
    d = doodle(top=t); d["pal"] = {**d["pal"], "P": PINK, "Y": YELLOW, "B": BLUE}
    return d

FW_A = firework(GOLD, WHITE, YELLOW)
FW_B = firework(MAGENTA, CYAN, WHITE)
DOGS = (party_beagle(), party_doodle())

def strip(pose):
    cols = (FW_A[pose] + blank_cols(4)
            + word_cols("HAPPY", GOLD) + blank_cols(4) + word_cols("NEW", WHITE) + blank_cols(4)
            + word_cols("YEAR", CYAN) + blank_cols(4)
            + FW_B[pose] + blank_cols(4) + word_cols("2027", MAGENTA) + blank_cols(6))
    for dog in DOGS:
        cols += art_cols(dog_art(dog, pose), {**BASE_PAL, **dog["pal"]}) + blank_cols(6)
    return cols_to_img(cols)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "banner_newyear_2027.gif"
    frames, L = scroll_frames(strip)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=150, loop=0)
    lz = [encode(frame_codes(f)) for f in frames]
    print(f"{out}: {len(frames)} frames, banner {L} px, {sum(map(len, lz))} bytes compressed")
