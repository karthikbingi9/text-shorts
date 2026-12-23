"""Offline pitch development, review evidence and local memory."""

import re
import random
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from .contract import require, load
from .speech import DIRECTION
from .stage import THEMES

ROOT = Path(__file__).resolve().parents[1]
SCORES = dict(
    hook=15,
    story=15,
    comedy=15,
    dialogue=10,
    twist=15,
    voice=10,
    pacing=10,
    media=5,
    originality=5,
)
ALIASES = {
    word: group[0]
    for group in [
        (
            "charge",
            "charges",
            "charging",
            "bills",
            "billed",
            "billing",
            "fee",
            "tax",
            "invoice",
        ),
        ("boss", "manager", "supervisor", "employer"),
        ("rent", "rental", "lease"),
        ("pay", "paid", "paying", "payment"),
        ("friend", "buddy", "pal"),
        ("steal", "stole", "stolen", "swiped"),
        ("roommate", "roomie", "flatmate"),
        ("dog", "puppy", "pup"),
        ("car", "vehicle", "auto"),
        ("wedding", "marriage", "ceremony"),
        ("phone", "cellphone", "mobile"),
    ]
    for word in group
}


def norm(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def concepts(text):
    return {
        ALIASES.get(w, w)
        for w in norm(text).split()
        if w
        not in "a an the to of is my our his her that in and for at with on by it me your from".split()
    }


def similar(a, b):
    if norm(a) == norm(b):
        return True
    x, y = concepts(a), concepts(b)
    if min(len(x), len(y)) >= 3 and len(x & y) / len(x | y) >= 0.72:
        return True
    return (
        min(len(a), len(b)) >= 16
        and SequenceMatcher(None, norm(a), norm(b)).ratio() >= 0.85
    )


def keys(story):
    msgs = story["messages"]
    return dict(
        premise=[story["premise"]],
        opener=[msgs[0]["text"]],
        twist=[story["twist"]],
        punchlines=[msgs[-1]["text"]],
        dialogue=[" ".join(r["text"] for r in msgs)],
        lines=[r["text"] for r in msgs[1:-1] if len(r["text"].split()) >= 6],
    )


def conflict(story, history):
    k = keys(story)
    for h in [item for row in history for item in [row, *row.get("revisions", [])]]:
        for field, vals in k.items():
            for x in vals:
                if any(similar(x, v) for v in h["keys"].get(field, [])):
                    return f"{field} matches {h['id']}"


def valid_entry(r):
    if (
        not isinstance(r, dict)
        or not isinstance(r.get("id"), str)
        or not r["id"].strip()
    ):
        return False
    keys = r.get("keys")
    if (
        not isinstance(keys, dict)
        or not keys
        or not all(
            isinstance(v, list) and all(isinstance(t, str) and norm(t) for t in v)
            for v in keys.values()
        )
    ):
        return False
    if "gameplay" in r:
        g = r["gameplay"]
        if not (
            isinstance(g, list)
            and len(g) == 3
            and isinstance(g[0], str)
            and type(g[1]) is type(g[2]) is int
            and 0 <= g[1] < g[2]
        ):
            return False
    revisions = r.get("revisions", [])
    return isinstance(revisions, list) and all(valid_entry(h) for h in revisions)


def memory(path):
    data = load(path) if path.exists() else []
    require(
        isinstance(data, list) and all(valid_entry(r) for r in data),
        "invalid history, restore a valid snapshot",
    )
    require(len({r["id"] for r in data}) == len(data), "duplicate history id")
    return data


def validate(s):
    for k in ("title", "genre", "topic", "premise", "twist", "clue"):
        require(isinstance(s[k], str) and norm(s[k]), "empty " + k)
    require(
        re.fullmatch(r"\w+", s["topic"]) and len(s["title"]) <= 85, "topic or title"
    )
    chars = s["characters"]
    require(set(chars) == {"BLUE", "GRAY"}, "two cast members required")
    for field in ("name", "voice", "trait"):
        require(
            len({norm(c[field]) for c in chars.values()} - {""}) == 2,
            "distinct " + field,
        )
    require(all(0.85 <= c["speed"] <= 1.25 for c in chars.values()), "cast speed")
    rows = s["messages"]
    require(isinstance(rows, list) and 7 <= len(rows) <= 40, "7 to 40 messages")
    require({r["speaker"] for r in rows} == set(chars), "missing speaker")
    for i, r in enumerate(rows):
        text = r["text"]
        require(
            isinstance(text, str)
            and norm(text)
            and text.isprintable()
            and len(text) <= 108
            and r["delivery"] in DIRECTION,
            f"check line {i + 1}",
        )
        require(norm(r.get("spoken", text)), "missing dialogue")
        if "reply" in r:
            require(
                type(r["reply"]) is int and 1 <= r["reply"] <= i,
                "reply must point backwards",
            )
        if "reaction" in r:
            require(r["reaction"] in ("HA", "!!", "?", "♥"), "reaction")
        if "read" in r:
            require(r["read"] is True and r["speaker"] == "BLUE", "read receipt")
        if "card" in r:
            require(
                isinstance(r["card"], list)
                and len(r["card"]) == 2
                and all(isinstance(t, str) and t.strip() for t in r["card"]),
                "card shape",
            )
    require(s.get("theme", THEMES[0]) in THEMES, "theme")
    require(len(rows[0]["text"].split()) <= 10, "shorten opening")
    require(len(set(norm(r["text"]) for r in rows)) == len(rows), "repeated line")


def critique(s, cut=None):
    rows = s["messages"]
    texts = [r["text"] for r in rows]
    lengths = [len(t.split()) for t in texts]
    switch = sum(a["speaker"] != b["speaker"] for a, b in zip(rows, rows[1:]))
    clue = concepts(s["clue"])
    checks = [
        (
            "hook",
            lengths[0] <= 8 and not re.match("hey|hello|hi ", texts[0], re.I),
            "open on the disputed object in eight words",
        ),
        ("clarity", lengths[1] < 13, "give the other side a short concrete answer"),
        (
            "plant",
            any(clue & concepts(t) for t in texts[:-2]),
            "plant the clue before the reveal",
        ),
        ("dialogue", max(lengths) <= 15, "split or trim the longest line"),
        ("momentum", switch >= len(rows) * 0.52, "break a monologue with a challenge"),
        (
            "contrast",
            len({r["delivery"] for r in rows}) >= 4,
            "vary the reactions as the stakes change",
        ),
        ("payoff", lengths[-1] <= 10, "end on the decisive noun"),
        (
            "replay",
            bool(concepts(" ".join(texts[:4])) & concepts(" ".join(texts[-3:]))),
            "echo an early detail",
        ),
        (
            "filler",
            not any(
                re.search(
                    r"\b(as you know|in conclusion|let me explain|plot twist)\b",
                    t,
                    re.I,
                )
                for t in texts
            ),
            "remove explanation",
        ),
    ]
    if cut:
        starts = [e["frame"] / cut["fps"] for e in cut["events"]] + [
            cut["frames"] / cut["fps"]
        ]
        checks.extend(
            [
                (
                    "pace",
                    max(b - a for a, b in zip(starts, starts[1:])) < 5,
                    "break the longest pause or speech",
                ),
                ("entry", starts[1] <= 2.5, "cut syllables from the opening"),
            ]
        )
    return dict(
        points=sum(int(ok) for _, ok, _ in checks),
        possible=len(checks),
        notes={k: note for k, ok, note in checks if not ok},
    )


def editorial(review, report, provider):
    if not review:
        return dict(status="REVIEW", total=None, needs=list(SCORES))
    require(review["sha256"] == report["sha256"], "review is for another export")
    for field, limit in SCORES.items():
        mark = review["scores"][field]
        require(
            type(mark) is int
            and 0 <= mark <= limit
            and review["reasons"][field].strip(),
            "check " + field,
        )
    total = sum(review["scores"][k] for k in SCORES)
    passed = all(
        review.get(k) is True
        for k in ("listened", "muted", "sync", "rights", "plot", "original")
    )
    verified = passed and total >= 90 and report["mix_in_range"] and provider != "flite"
    return dict(
        status="VERIFIED" if verified else "REVIEW", total=total, assessment=review
    )


def select(pool, count, history, seed):
    rng = random.Random(seed)
    pool = list(pool)
    rng.shuffle(pool)
    selected = []
    log = []
    prior = list(history)
    recent = Counter(x.get("genre") for x in prior[-30:])
    ranked = []
    for n, s in enumerate(pool):
        try:
            validate(s)
            q = critique(s)
            reason = conflict(s, history)
            if q["points"] < 6:
                reason = "weak draft: " + str(q["notes"])
            log.append(dict(index=n, title=s["title"], checks=q, rejection=reason))
            if not reason:
                ranked.append((q["points"] - 0.25 * recent[s["genre"]], s, log[-1]))
        except (TypeError, ValueError, KeyError, IndexError, AttributeError) as exc:
            log.append(dict(index=n, rejection=str(exc)))
    while ranked and len(selected) < count:
        seen = {s["genre"] for s in selected}
        ranked.sort(key=lambda x: (x[1]["genre"] not in seen, x[0]), reverse=True)
        _, s, item = ranked.pop(0)
        reason = conflict(s, prior[len(history) :])
        if reason:
            item["rejection"] = reason
            continue
        selected.append(s)
        item["slot"] = len(selected)
        prior.append(dict(id="slot " + str(len(selected)), keys=keys(s)))
    return selected, log


def metadata(s):
    tags = list(
        dict.fromkeys(
            [
                "#" + re.sub(r"\W", "", x.lower())
                for x in [
                    s["topic"],
                    s["genre"],
                    "textstories",
                    "comedy",
                    "shorts",
                    "fiction",
                    "chat",
                ]
            ]
        )
    )[:5]
    return dict(
        title=s["title"],
        description=s["premise"] + " A fictional text conversation.",
        hashtags=tags,
        characters=s["characters"],
    )


def pitch(seed, provider):
    """Expand authored story beats into directed dialogue with competing openings."""
    rng = random.Random(seed)
    deck = load(ROOT / "examples/beats.json")
    actors = (
        ["af_heart", "am_michael", "af_bella", "am_puck", "af_sarah", "am_fenrir"]
        if provider == "kokoro"
        else ["slt", "rms", "awb", "kal"]
    )
    for i, beat in enumerate(deck):
        genre, title, topic, setup, clue, twist, names, traits, hooks, turns, card = (
            beat
        )
        cast = {
            side: dict(
                name=names[j],
                trait=traits[j],
                voice=actors[(i + j) % len(actors)],
                speed=[1.0, 0.98][j],
            )
            for j, side in enumerate(("GRAY", "BLUE"))
        }
        versions = []
        for hook in hooks:
            messages = []
            for k, t in enumerate([hook, *turns]):
                mood = (
                    "deadpan"
                    if k == len(turns)
                    else "confused"
                    if t.endswith("?")
                    else "urgent"
                    if t.endswith("!")
                    else rng.choice(
                        ["dry", "teasing"]
                        if k % 2
                        else ["annoyed", "hesitant", "pleased"]
                    )
                )
                messages.append(
                    dict(text=t, speaker="BLUE" if k % 2 else "GRAY", delivery=mood)
                )
            messages[card[0] - 1]["card"] = card[1:]
            versions.append(
                dict(
                    genre=genre,
                    title=title,
                    topic=topic,
                    premise=setup,
                    clue=clue,
                    twist=twist,
                    characters=cast,
                    messages=messages,
                )
            )
        yield max(
            versions,
            key=lambda s: (
                critique(s)["points"],
                -abs(len(s["messages"][0]["text"]) - 33),
            ),
        )
