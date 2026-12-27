"""Shared pieces for curtain banners (Claude). Recreated 2026-12-27 from the dog pack + the final
11/27 adjustments (beagle on shared ground, doodle in pointer pose, 7-row 2-wide legs, shorter neck,
both dogs moved up 2 rows), and the uploader's encoding (rgb->code snapping, LED order, LZ4)."""
import colorsys, base64
import lz4.block
from PIL import Image

def code_rgb(hue, sat, val):
    r, g, b = colorsys.hsv_to_rgb(hue / 120, sat / 15, val / 31)
    return (round(r * 255), round(g * 255), round(b * 255))

def to_code(rgb):                      # == native_upload/image_to_curtain rgb_to_hsv16
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    if v < 0.08: return 0
    return ((round(h * 120) % 120) << 9) | ((15 if s >= 0.35 else 0) << 5) | max(1, round(v * 31))

def led_index(x, y): return (19 - x) * 20 + y

def frame_codes(img20):
    c = [0] * 400
    for y in range(20):
        for x in range(20): c[led_index(x, y)] = to_code(img20.getpixel((x, y)))
    return c

def encode(codes): return lz4.block.compress(b"".join(v.to_bytes(2, "big") for v in codes), store_size=False)
def decode(body):
    raw = lz4.block.decompress(body, uncompressed_size=800)
    return [int.from_bytes(raw[i:i + 2], "big") for i in range(0, 800, 2)]

BLACK, RED, GREEN, WHITE = (0, 0, 0), (255, 0, 0), (0, 200, 0), (255, 255, 255)
YELLOW, ORANGE, BLUE = (255, 230, 0), (255, 110, 0), (0, 60, 255)

FONT = {
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "C": ["01110","10001","10000","10000","10000","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "2": ["01110","10001","00001","00010","00100","01000","11111"],
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
}
def blank_cols(n): return [[BLACK] * 20 for _ in range(n)]
def word_cols(word, colour):
    cols = []
    for ci, ch in enumerate(word):
        if ci: cols += blank_cols(1)
        g = FONT[ch]
        for x in range(5):
            col = [BLACK] * 20
            for gy in range(7):
                if g[gy][x] == "1": col[3 + 2 * gy] = col[4 + 2 * gy] = colour
            cols.append(col)
    return cols
def art_cols(art, pal):
    assert len(art) == 20 and len({len(r) for r in art}) == 1, [len(r) for r in art]
    return [[pal[art[y][x]] for y in range(20)] for x in range(len(art[0]))]

WREATH = ["...........",".RRR...RRR.","..RRR.RRR..","..GGRRRGG..",".GG.R.R.GG.","GG.R...R.GG",
          "GG.......GG","GR.......GG","GG.......GG","GG.......RG","GG.......GG","RG.......GG",
          "GG.......GG",".GG.....GG.",".GGR...RGG.","..GGGRGGG..","....GGG....","...........",
          "...........","..........."]
HAT = [".............",".............",".............","....RRRRR....","..RRRRRRRRR..",
       ".RRRRRRRRRRR.",".RRRRRRRRRRRR","RRRRRRRR...RR","RRRRRRRR...RR","RRRRRRRRR.WWW",
       "RRRRRRRRR.WWW","RRRRRRRRR..W.","WWWWWWWWWWW..","............."] + ["............."] * 6
BASE_PAL = {".": BLACK, "G": GREEN, "R": RED, "W": WHITE}

def tree_cols():
    rows = [["."] * 20 for _ in range(20)]
    def span(y, half):
        for x in range(10 - half, 10 + half): rows[y][x] = "G"
    rows[0][9] = rows[0][10] = "Y"; rows[1][8:12] = list("YYYY")
    for y, h in zip(range(2, 6), [1, 1, 2, 2]): span(y, h)
    for y, h in zip(range(6, 11), [1, 2, 2, 3, 3]): span(y, h)
    for y, h in zip(range(11, 17), [2, 2, 3, 3, 4, 4]): span(y, h)
    for y, x, c in [(4, 9, "R"), (8, 11, "B"), (10, 7, "Y"), (13, 11, "R"), (15, 7, "B"), (16, 12, "Y")]: rows[y][x] = c
    for y in (17, 18): rows[y][9] = rows[y][10] = "O"
    pal = {".": BLACK, "G": GREEN, "Y": YELLOW, "R": RED, "B": BLUE, "O": ORANGE}
    return [[pal[rows[y][x]] for y in range(20)] for x in range(6, 14)]

# ---- dogs, final 11/27 versions (Santa hats) ----
BEAGLE_TOP = ["................"] * 5 + ["....RRRW........","..RRRR.........W",".WWWWW.........W",
    ".TT.TO.........T","WTTTTOTTTTTTTTT.","WWTTTOTTTTTTTTT.",".....OTTTTTTTTT.",".....O.TTTTTTTTT"[:16],
    "......WWWWWWWWW."]
BEAGLE_TOP[12] = ".....O.TTTTTTTT."
def beagle(top=None):
    return dict(top=top or BEAGLE_TOP,
        legs={0: [(7, 7), (9, 9), (12, 12), (14, 14)], 1: [(7, 5), (9, 10), (12, 11), (14, 15)]},
        rows=(14, 15, 16), leg="W", pal={"T": (255, 200, 40), "O": (230, 90, 0)})
DOODLE_TOP = [".....RRW...........A","...RRRR...........AO","..WWWWW..........OO.","..OOOOO..........O..",
    ".OOAAOO.........OO..","AOOAAOOOOOOOOAOOOOO.","AA.AAOOOOAOOOOOOAOO.","...AA.OOOOOAOOOOOOO.",
    "........OOOOOOOOOO..",".........OOO....OOO."]
def doodle(coat=None, curls=None, top=None):
    coat = coat or code_rgb(9, 15, 18); curls = curls or code_rgb(12, 15, 24)
    return dict(top=top or DOODLE_TOP,
        legs={0: [(9, 9), (12, 12), (15, 15), (18, 18)], 1: [(9, 7), (12, 13), (15, 14), (18, 18)]},
        rows=(10, 11, 12, 13, 14, 15, 16), leg="O", leg_w=2, pal={"O": coat, "A": curls})

def dog_art(dog, pose):
    w = len(dog["top"][0]); assert all(len(r) == w for r in dog["top"]), [len(r) for r in dog["top"]]
    rows = [list(r) for r in dog["top"]] + [list("." * w) for _ in range(20 - len(dog["top"]))]
    n = len(dog["rows"]) - 1
    for hip, foot in dog["legs"][pose]:
        for i, y in enumerate(dog["rows"]):
            x = round(hip + (foot - hip) * i / n)
            for dx in range(dog.get("leg_w", 1)):
                if 0 <= x + dx < w: rows[y][x + dx] = dog["leg"]
    return ["".join(r) for r in rows]

def scroll_frames(strip_for_pose, steps=(1, 2)):
    """strip_for_pose(pose) -> PIL strip (pose 0/1). Seamless loop, poses swap every 2 frames."""
    strips = [strip_for_pose(0), strip_for_pose(1)]
    L = strips[0].width; assert strips[1].width == L
    frames, off, k = [], 0, 0
    while off < L:
        src = strips[(k // 2) % 2]
        f = Image.new("RGB", (20, 20))
        for x in range(20):
            for y in range(20): f.putpixel((x, y), src.getpixel(((off + x) % L, y)))
        frames.append(f); off += steps[k % len(steps)]; k += 1
    return frames, L

def cols_to_img(cols):
    im = Image.new("RGB", (len(cols), 20))
    for x, col in enumerate(cols):
        for y, c in enumerate(col): im.putpixel((x, y), c)
    return im
