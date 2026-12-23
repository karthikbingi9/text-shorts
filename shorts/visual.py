"""Video port of Saganaki22/iSpoof's chat display. Copyright 2025 Saganaki22.

Apache-2.0, see ui/ispoof/LICENSE. Modified for dark mode, fixed-frame playback,
measured wrapping, no browser, and small-screen visible page boundaries.
"""
import io
import os
import re
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from .contract import require

WIDTH, HEIGHT = 886, 826
SKIN = Path(__file__).resolve().parents[1]/"ui/ispoof/chat.css"


def styles(path):
    """Read only the flat iSpoof declarations and their .shorts overrides."""
    text = re.sub(r"/\*.*?\*/","",path.read_text(encoding="utf-8"),flags=re.S)
    result = {}
    for selector,body in re.findall(r"([^{}]+)\{([^{}]+)\}",text):
        name = selector.strip().removeprefix(".shorts ")
        values = result.setdefault(name,{})
        for part in body.split(";"):
            if part.strip():
                prop,value = part.split(":",1)
                values[prop.strip()] = value.strip()
    return result


CSS = styles(SKIN)


def px(value):
    require(value.endswith("px"),f"expected a CSS pixel value, got {value}")
    return round(float(value[:-2])*WIDTH/375)


def font(size):
    try:
        return ImageFont.truetype(os.getenv("SHORTS_FONT","DejaVuSans.ttf"),size)
    except OSError as exc:
        raise ValueError("set SHORTS_FONT to a readable local TTF/OTF file") from exc


def header():
    avatar = CSS[".contact-photo"]
    im = Image.new("RGBA",(WIDTH,126),"#151516")
    d = ImageDraw.Draw(im)
    blue = CSS[".user-bubble"]["background"]
    d.line([(48,39),(26,60),(48,81)],blue,6)
    d.text((63,60),"11",blue,font(37),anchor="lm")
    w,h = px(avatar["width"]),px(avatar["height"])
    d.ellipse((443-w//2,6,443+w//2,6+h),fill=avatar["background"])
    name = "Unknown"
    d.text((443,6+h//2),name[0].upper(),avatar["color"],font(px(avatar["font-size"])),anchor="mm")
    d.text((443,100),name+" ›","white",font(28),anchor="mm")
    # iSpoof video-call glyph, scaled from its 256 x 256 viewBox.
    def point(x,y):
        return round(765+x/4),round(28+y/4)
    d.rounded_rectangle([point(24,64),point(200,192)],2,outline=blue,width=4)
    d.line([point(200,112),point(248,80),point(248,176),point(200,144)],blue,4)
    return im


def rounded(w,h,radii,fill):
    # Four independent CSS corners, clockwise from the upper left.
    mask = Image.new("L",(w*2,h*2),255)
    for i,r in enumerate(radii):
        r = min(r,w//2,h//2)*2
        if r == 0:
            continue
        arc = Image.new("L",(2*r,2*r))
        ImageDraw.Draw(arc).ellipse((0,0,2*r-1,2*r-1),fill=255)
        x = int(i in (1,2))
        y = int(i in (2,3))
        mask.paste(arc.crop((r*x,r*y,r*(x+1),r*(y+1))),(x*(w*2-r),y*(h*2-r)))
    im = Image.new("RGBA",(w,h),fill)
    im.putalpha(mask.resize((w,h),Image.Resampling.LANCZOS))
    return im


def bubble(row, size, theme=None):
    base = CSS[".message-bubble"]
    side = CSS[".user-bubble" if row["speaker"]=="BLUE" else ".contact-bubble"]
    if theme and row["speaker"] == "BLUE":
        side = dict(side, background=CSS["."+theme]["background"])
    pad_y,pad_x = map(px,base["padding"].split())
    face = font(size)
    # Standalone emoji can use a system color font. Reject unsupported
    # joined sequences rather than burning missing-glyph boxes into the video.
    icons = {}
    text = row['text']
    if theme:
        missing=bytes(face.getmask(chr(0x10ffff)))
        for c in set(text):
            if ord(c)>=0x1f000 or (ord(c)>127 and bytes(face.getmask(c))==missing):
                require(ord(c)>=0x1f000 and '\u200d' not in text,'unsupported glyph or sequence')
                emoji=ImageFont.truetype(os.getenv("SHORTS_EMOJI","NotoColorEmoji.ttf"),109)
                require(bytes(emoji.getmask(c))!=bytes(emoji.getmask(chr(0x10ffff))),'missing emoji')
                icons[c]=emoji
        if icons:
            require(all(w in icons or not set(w)&icons.keys() for w in text.split()),
                    'separate emoji with spaces')
    def length(line):
        return sum(size if c in icons else face.getlength(c) for c in line) if icons else face.getlength(line)
    limit = px(base["max-width"])-2*pad_x
    lines = [""]
    for word in row["text"].split():
        require(length(word)<=limit, "unbreakable word too wide")
        line = (lines[-1]+" "+word).strip()
        if length(line)>limit:
            lines.append(word)
        else:
            lines[-1] = line
    step = round(float(base["line-height"])*size)
    widths = [(0,0,round(length(line)),size) if icons else face.getbbox(line) for line in lines]
    w = max(72,max(box[2]-box[0] for box in widths)+2*pad_x)
    h = step*len(lines)+2*pad_y
    im = rounded(w,h,[px(x) for x in side["border-radius"].split()],side["background"])
    d = ImageDraw.Draw(im)
    for i,(line,(x0,y0,x1,y1)) in enumerate(zip(lines,widths)):
        x = pad_x if len(lines)>1 else (w-x1+x0)//2
        y = pad_y+i*step+(step-y1+y0)//2
        if not icons:
            d.text((x-x0,y-y0),line,fill=side["color"],font=face)
        else:
            for c in line:
                if c in icons:
                    tile=Image.new('RGBA',(160,160))
                    ImageDraw.Draw(tile).text((80,80),c,font=icons[c],anchor='mm',embedded_color=True)
                    im.alpha_composite(tile.resize((size,size),Image.Resampling.LANCZOS),(round(x),y))
                else:
                    d.text((round(x),y+size//2),c,anchor="lm",fill=side["color"],font=face)
                x+=length(c)
    return im


def photo(path,available):
    css = CSS[".message-bubble img"]
    with Image.open(path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGBA")
    im.thumbnail((px(css["max-width"]),min(available,px(css["max-height"]))),
                 Image.Resampling.LANCZOS)
    require(im.width >= 120 and im.height >= 100, f"image too small in chat {path}")
    mask = Image.new("L",im.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,im.width-1,im.height-1),
                                         radius=px(css["border-radius"]),fill=255)
    im.putalpha(mask)
    return im


def layout(slot, rows, events):
    first = rows[0]["page"] == 1
    parts = []
    used = 0
    if first:
        parts.append((0,header(),False,True))
        used = 132
    for size in range(px(CSS[".message-bubble"]["font-size"]),35,-2):
        messages = [bubble(row,size) for row in rows]
        need = used + sum(im.height + 9 for im in messages)
        if need <= HEIGHT and (not any("image" in e for e in events) or HEIGHT-need >= 186):
            break
    else:
        raise ValueError(f"page {rows[0]['page']} overflows, shorten or reflow the replies")
    for row,event,im in zip(rows,events,messages):
        blue = row["speaker"]=="BLUE"
        parts.append((event["frame"],im,blue,False))
        if "image" in event:
            pic = photo(slot/event["image"], HEIGHT - need)
            parts.append((event["image_frame"],pic,blue,False))
    # Reserve final page geometry, but paint black only behind visible material.
    y = min(234, HEIGHT-sum(im.height+6 for _,im,_,_ in parts))
    require(y >= 0, "panel height exceeded")
    items = []
    for time,im,blue,head in parts:
        x = 0 if head else (WIDTH-im.width-23 if blue else 23)
        items.append((time,im,x,y,blue,head))
        y += im.height+6
    return items


def panel(items, frame, test=False):
    im = Image.new("RGBA",(WIDTH,HEIGHT+90 if test else HEIGHT))
    d = ImageDraw.Draw(im)
    visible = [p for p in items if p[0] <= frame]
    if visible:
        d.rectangle((0,items[0][3],WIDTH-1,max(y+pic.height+4 for _,pic,x,y,b,h in visible)-1),
                    fill="black")
    for time,pic,x,y,blue,head in visible:
        age = frame-time
        if not head and 0 < time and age < 6:
            scale = 1 - .075*(1-age/6)**3
            w,h = round(pic.width*scale),round(pic.height*scale)
            x += (pic.width-w) if blue else 0
            y += pic.height-h
            pic = pic.resize((w,h),Image.Resampling.LANCZOS)
        im.alpha_composite(pic,(x,y))
    if test:
        d.rectangle((0,HEIGHT+28,WIDTH,HEIGHT+81), fill="#52152f")
        d.text((WIDTH//2,HEIGHT+54),"LAYOUT TEST  /  NOT FOR RELEASE","white",font(27),anchor="mm")
    return im


def stream(slot,rows,cut,pipe,test=False):
    for page,group in groupby(zip(rows,cut["events"]), lambda pair:pair[0]["page"]):
        page_rows,events = zip(*group)
        items = layout(slot,page_rows,events)
        cached = None
        for frame in range(events[0]["frame"],events[-1]["clear_frame"]):
            if cached is None or any(0 <= frame-at <= 6 for at,*_ in items):
                buf = io.BytesIO()
                panel(items,frame,test).save(buf,format="PNG",compress_level=2)
                cached = buf.getvalue()
            pipe.write(cached)
