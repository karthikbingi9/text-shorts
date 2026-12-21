"""Validate the V3 message format and derive the cut from real WAV lengths."""
import json
import re
import wave
from itertools import groupby
from pathlib import Path

FPS, RATE, SPF = 60, 48000, 800
LOCK = ["That's it.", "I'M LOCKING IN.", "What???"]
DROPS = ["IMG_1", "IMG_2", "IMG_3"]
POPS = {"IMESSAGE_POP", "IMAGE_POP", "VINE_BOOM", "BLEEP"}
SLOTS = ["VIDEO_01_MORNING", "VIDEO_02_AFTERNOON", "VIDEO_03_NIGHT"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def save(path, data):
    path = Path(path)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def validate(rows):
    require(isinstance(rows, list) and rows, "renderer.json must contain an array of bubbles")
    previous = 0
    for n, row in enumerate(rows, 1):
        tag = f"bubble {n}"
        require(isinstance(row, dict) and
                {"page","speaker","text","image_id","sfx","clear_after"} <= row.keys(),
                f"{tag} missing fields")
        page = row["page"]
        require(type(page) is int and 1 <= page <= 9 and previous <= page <= previous + 1,
                f"{tag} page sequence")
        require(row["speaker"] in ("GRAY", "BLUE"), f"{tag} speaker")
        require(isinstance(row["text"], str) and row["text"].strip() and
                not any(c in row["text"] for c in "\n\r|"), f"{tag} invalid display text")
        require(row["image_id"] in [None, *DROPS], f"{tag} image_id")
        cues = row["sfx"]
        require(isinstance(cues, list) and all(isinstance(x, str) for x in cues)
                and set(cues) <= POPS and len(cues) == len(set(cues))
                and "IMESSAGE_POP" in cues, f"{tag} cue list")
        require(("IMAGE_POP" in cues) == bool(row["image_id"]), f"{tag} image pop")
        if previous:
            require(rows[n-2]["clear_after"] is (previous != page), f"bubble {n-1} clear_after")
        previous = page
    require(previous == 9 and rows[-1]["clear_after"] is True, "end on page 9 with clear_after")
    require(rows[0]["speaker"] == "GRAY" and len(rows[0]["text"].split()) < 10,
            "Gray must open in fewer than ten words")
    require([(r["image_id"],r["page"]) for r in rows if r["image_id"]] ==
            list(zip(DROPS, (1,3,9))) and rows[-1]["image_id"] == DROPS[-1],
            "place images on page 1, page 3 and the last bubble")
    require(1 <= sum("BLEEP" in r["sfx"] for r in rows) <= 2, "use 1–2 masked lines")
    volley = [r for r in rows if r["page"] in (5,6)]
    require(12 <= len(volley) <= 14 and volley[-1]["speaker"] == "GRAY" and
            all(len(r["text"].split()) <= 3 for r in volley) and
            all(a["speaker"] != b["speaker"] for a,b in zip(volley,volley[1:])),
            "pages 5–6 need 12–14 alternating jabs of 1–3 words ending with Gray")
    end = [r for r in rows if r["page"] >= 7]
    require(len(end) == 15 and [r["text"] for r in end[:3]] == LOCK and
            [r["speaker"] for r in end] == ["BLUE","BLUE","GRAY"] + ["BLUE"]*10 + ["GRAY","BLUE"],
            "finale needs the signature, ten Blue lines, Gray concession and Blue payoff")
    for i in range(3,13,2):
        require(end[i]["page"] == end[i+1]["page"] and "VINE_BOOM" in end[i+1]["sfx"],
                f"keep finale pair {(i-1)//2} together and mark its closing impact")
    words = sum(len(r["text"].split()) for r in rows)
    warnings = []
    if not 220 <= words <= 270:
        warnings.append("check spoken word count and actual duration")
    if not 44 <= len(rows) <= 54:
        warnings.append("outside the bubble target")
    for page, group in groupby(rows, lambda r:r["page"]):
        if len(list(group)) > (7 if page in (5,6) else 6):
            warnings.append(f"check layout on page {page}")
    return {"bubbles":len(rows), "display_words":words, "warnings":warnings}


def describe(rows):
    return "\n".join(f"[PAGE_{r['page']}] | [{r['speaker']}] | [{r['text']}] | "
                     f"[{', '.join(r['sfx'])}] | [{r['image_id'] or '-'}]" for r in rows) + "\n"


def frames(samples):
    return (samples + SPF - 1) // SPF


def wav_length(path):
    with wave.open(str(path), "rb") as f:
        require((f.getframerate(), f.getnchannels(), f.getsampwidth()) == (RATE,1,2)
                and f.getnframes() > 0, f"{path} must be nonempty mono PCM16 at 48 kHz")
        size = f.getnframes()
        require(len(f.readframes(size)) == 2*size, f"truncated voice file {path}")
        return size


def timeline(rows, lengths, cues):
    validate(rows)
    require(len(rows) == len(lengths) and all(type(s) is int and s > 0 for s in lengths),
            "one positive measured sample count per line")
    bleeps, images = cues.get("bleeps", {}), cues.get("images", {})
    require(set(bleeps) == {str(i) for i,r in enumerate(rows,1) if "BLEEP" in r["sfx"]},
            "cues.json must mark each bleep by one-based bubble number")
    require(set(images) == set(DROPS), "supply the three image offsets in samples")
    start = 0
    events = []
    for n, (r, size) in enumerate(zip(rows, lengths), 1):
        event = dict(index=n, page=r["page"], frame=start//SPF, voice=f"voiceovers/{n:03}.wav",
                     voice_sample=start, samples=size, sfx={"IMESSAGE_POP":start})
        if "VINE_BOOM" in r["sfx"]:
            event["sfx"]["VINE_BOOM"] = start + max(0, size - 1440)
        if str(n) in bleeps:
            a,b = bleeps[str(n)]
            require(type(a) is type(b) is int and 0 <= a < b <= size, f"bad bleep bounds {n}")
            event["sfx"]["BLEEP"] = start + a
            event["bleep_end_sample"] = start + b
        drop = r["image_id"]
        if drop:
            off = images[drop]
            require(type(off) is int and 0 <= off < size, f"bad offset for {drop}")
            when = frames(start + off)
            require(drop != "IMG_1" or when < 180, "hook picture must land before 3s")
            event.update(image=f"assets/{drop}.png", image_frame=when)
            event["sfx"]["IMAGE_POP"] = when*SPF
        events.append(event)
        # Add two frames after speech, or one inside the volley. Rounding costs <1 frame.
        start = (frames(start+size) + (1 if r["page"] in (5,6) else 2))*SPF
    last = events[-1]
    total = max(frames(last["voice_sample"]+last["samples"]), last["image_frame"]+6) + 72
    require(3600 <= total <= 5400, f"measured {total/FPS:.3f}s outside 60–90s, revise speech")
    clear = total
    for i in reversed(range(len(events))):
        event = events[i]
        if rows[i]["clear_after"] and i+1 < len(events):
            clear = events[i+1]["frame"]
        event["clear_frame"] = clear
        if "image" in event:
            event["image_end_frame"] = clear
            require(clear-event["image_frame"] >= 36, f"image {event['index']} disappears too soon")
    return {"fps":FPS, "sample_rate":RATE, "frames":total, "music_frame":events[-15]["frame"],
            "events":events}


def plan(slot):
    rows = load(slot/"renderer.json")
    result = timeline(rows, [wav_length(slot/f"voiceovers/{n:03}.wav")
                             for n in range(1,len(rows)+1)], load(slot/"cues.json"))
    save(slot/"timeline.json",result)
    (slot/"script.txt").write_text(describe(rows), encoding="utf-8")
    return rows,result


def keys(rows, meta):
    """Literal duplicate checks complement editorial review for reworded ideas."""
    def norm(s):
        return " ".join(re.findall(r"\w+", s.casefold()))
    result = {field:[norm(meta[field])] for field in ("premise","twist","receipt","final_visual")}
    result["opener"] = [norm(rows[0]["text"])]
    result["jabs"] = [norm(r["text"]) for r in rows if r["page"] in (5,6)]
    result["punchlines"] = [norm(r["text"]) for r in rows if "VINE_BOOM" in r["sfx"]]+[norm(rows[-1]["text"])]
    endings = [norm(r["text"]).split()[-1] for r in rows[-12:-2]]
    result["rhymes"] = [" ".join(sorted(endings[i:i+2])) for i in range(0,10,2)]
    return result


def compare(entries):
    seen, intervals = set(), []
    for entry in entries:
        for name, vals in entry["keys"].items():
            for value in vals:
                pair = (name,value)
                require(value and pair not in seen, f"repeated or empty {name} {value!r}")
                seen.add(pair)
        if "gameplay" in entry:
            source,start,end = entry["gameplay"]
            require(start < end and all(source != s or end <= a or start >= b
                                      for s,a,b in intervals), "overlapping gameplay")
            intervals.append((source,start,end))
