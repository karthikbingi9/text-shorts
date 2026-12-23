"""V4 scrolling iSpoof scene, evidence cards and original skyline backgrounds."""

import io
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from .visual import CSS, WIDTH, bubble, font, photo, rounded
from .contract import require

THEMES = ("blueberry", "iris", "lagoon")
H = 1210
TOP = 160
BOTTOM = H - 90


def label(draw, xy, text, size, color, limit, anchor="lm", bold=False):
    face = ImageFont.truetype("DejaVuSans-Bold.ttf", size) if bold else font(size)
    require(face.getlength(text) <= limit, "shorten label: " + text)
    draw.text(xy, text, font=face, fill=color, anchor=anchor)


def evidence(path, card, theme):
    im = Image.new("RGB", (650, 188), "#F4F5FF")
    d = ImageDraw.Draw(im)
    col = CSS["." + theme]["background"]
    d.rounded_rectangle((25, 25, 36, 162), 5, col)
    label(d, (64, 54), card[0], 30, col, 562, bold=True)
    label(d, (64, 119), card[1], 42, "#131428", 562, bold=True)
    im.save(path)


def panorama(path, theme, seed):
    """Build one seamless-height tracking shot. Crop advances at constant speed."""
    rng = random.Random(seed)
    w, h = 3000, 1920
    palette = [
        ("#121936", "#6A6ED1", "#FFC99B"),
        ("#241337", "#A460AA", "#FFAA88"),
        ("#081831", "#11556F", "#65D8CC"),
    ][THEMES.index(theme)]
    colors = np.array([tuple(bytes.fromhex(c[1:])) for c in palette])
    band = np.array([np.interp(np.arange(h), [0, 1030, 1650], c) for c in colors.T]).T
    im = Image.fromarray(np.repeat(band[:, None, :], w, axis=1).astype("uint8"))
    d = ImageDraw.Draw(im)
    for _ in range(800):
        x, y = rng.randrange(w), rng.randrange(1000)
        r = rng.choice([1, 1, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), "#DADAFD")
    for x in range(510, 3000, 1600):
        d.ellipse((x, 75, x + 104, 179), "#FFF2CB")
    for j, c in enumerate(["#393655", "#23223D", "#101323"]):
        x = -50
        while x < w:
            y = rng.randint(1350 + j * 130, 1620 + j * 110)
            width = rng.randint(52, 155)
            d.rectangle((x, y, x + width, h), c)
            if rng.random() < 0.45:
                d.rectangle((x + 20, y - 17, x + 43, y), c)
                d.line((x + 28, y - 60, x + 28, y), c, 4)
                d.ellipse((x + 25, y - 64, x + 31, y - 58), "#FFA478")
            for xx in range(x + 10, x + width - 9, 16):
                for yy in range(y + 15, h, 26):
                    if rng.random() < 0.26:
                        d.rectangle(
                            (xx, yy, xx + 5, yy + 10),
                            rng.choice(["#FFCF99", "#A3BFE1", "#827A9C"]),
                        )
            x += width + rng.randint(0, 10)
    im.save(path)


def base(story, theme):
    skin = CSS["." + theme]
    im = rounded(WIDTH, H, [60] * 4, skin["panel"])
    d = ImageDraw.Draw(im)
    x = WIDTH // 2
    name = story["characters"]["GRAY"]["name"]
    d.ellipse((x - 36, 17, x + 36, 89), skin["background"])
    label(d, (x, 53), name[0].upper(), 37, "white", 70, "mm", True)
    label(d, (x, 115), name + "  ›", 33, "white", 500, "mm", True)
    d.line([(62, 48), (42, 69), (62, 90)], skin["accent"], 6)
    d.rounded_rectangle((769, 51, 821, 87), 8, outline=skin["accent"], width=4)
    d.line([(822, 63), (840, 54), (840, 84), (822, 75)], skin["accent"], 4)
    d.line((24, 148, WIDTH - 24, 148), "#36394A", 2)
    return im


def block(slot, rows, i, event, theme):
    row = rows[i]
    blue = row["speaker"] == "BLUE"
    msg = bubble(row, 46, theme)
    extra = (50 if row.get("reply") else 0) + (54 if row.get("reaction") else 0)
    receipt = 44 if row.get("read") else 0
    im = Image.new("RGBA", (WIDTH, msg.height + extra + receipt + 14))
    x = WIDTH - msg.width - 44 if blue else 28
    require(x >= 24 and x + msg.width <= WIDTH - 24, "bubble outside safe bounds")
    if row.get("reply"):
        quote = rows[row["reply"] - 1]["text"]
        quote = quote if len(quote) <= 31 else quote[:30] + "…"
        label(
            ImageDraw.Draw(im),
            (WIDTH - 52 if blue else 34, 24),
            "↳  " + quote,
            29,
            "#BFBDD3",
            780,
            "rm" if blue else "lm",
        )
    im.alpha_composite(msg, (x, extra + 8))
    d = ImageDraw.Draw(im)
    if receipt:
        label(d, (WIDTH - 48, im.height - 23), "Read", 28, "#C2C5D9", 160, "rm")
    if row.get("reaction"):
        cx = x + 20 if blue else x + msg.width - 20
        d.ellipse(
            (cx - 29, extra - 52, cx + 29, extra + 6),
            "#FCD48E",
            outline="#161629",
            width=3,
        )
        label(d, (cx, extra - 23), row["reaction"], 21, "#141326", 54, "mm", True)
    return im


def pieces(slot, story, cut, theme):
    rows = story["messages"]
    items = []
    for i, e in enumerate(cut["events"]):
        items.append((e["frame"], block(slot, rows, i, e, theme)))
        if "image" in e:
            pic = photo(slot / e["image"], 260)
            canvas = Image.new("RGBA", (WIDTH, pic.height + 18))
            canvas.alpha_composite(
                pic, (WIDTH - 44 - pic.width if rows[i]["speaker"] == "BLUE" else 28, 6)
            )
            items.append((e["image_frame"], canvas))
    require(all(im.height <= BOTTOM - TOP for _, im in items), "message too tall")
    return items


def stream(slot, story, cut, theme, pipe):
    fps = cut["fps"]
    ease = round(0.19 * fps)
    items = pieces(slot, story, cut, theme)
    plate = base(story, theme)
    pending = [e["frame"] for e in cut["events"] if "typing" in e["sfx"]]
    cache = None
    for f in range(cut["frames"]):
        typing = any(t - round(0.32 * fps) <= f < t for t in pending)
        if cache is None or typing or any(0 <= f - t <= ease for t, _ in items):
            visible = [(t, im) for t, im in items if t <= f]
            t, last = visible[-1]
            p = 1 if not t else 1 - max(0, 1 - (f - t) / ease) ** 3
            keep = 0
            for _, piece in reversed(visible[:-1]):
                if keep + piece.height + last.height > BOTTOM - TOP:
                    break
                keep += piece.height
            # Remove whole older messages before easing the visible stack.
            # Reserve the new row at onset so its lowest line never enters below the mask.
            old = sum(pic.height for _, pic in visible[:-1])
            y = 12 - old + keep
            pane = Image.new("RGBA", (WIDTH, H - TOP - 12))
            for when, pic in visible:
                if y >= 0:
                    dy = round((20 if when == t else 6) * (1 - p))
                    require(
                        y + dy + pic.height <= pane.height, "bubble outside the panel"
                    )
                    pane.alpha_composite(pic, (0, y + dy))
                y += pic.height
            if typing:
                d = ImageDraw.Draw(pane)
                d.rounded_rectangle((28, y + 2, 138, y + 54), 24, "#303342")
                for k in range(3):
                    x = 59 + k * 24
                    yy = y + 29 - round(5 * math.sin(f * 15 / fps - k))
                    d.ellipse((x - 7, yy - 7, x + 7, yy + 7), "#C2C2D5")
            height = min(H, max(416, TOP + y + 88))
            current = plate.crop((0, 0, WIDTH, height))
            current.alpha_composite(pane, (0, TOP))
            if height < H:
                current.putalpha(
                    rounded(WIDTH, height, [60] * 4, "black").getchannel("A")
                )
                full = Image.new("RGBA", (WIDTH, H))
                full.alpha_composite(current, (0, (H - height) // 3))
                current = full
            buf = io.BytesIO()
            current.save(buf, format="PNG", compress_level=1)
            cache = buf.getvalue()
        pipe.write(cache)
