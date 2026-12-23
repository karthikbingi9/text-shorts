"""Private V4 batch runner. One history writer and independent slot workers."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
import zipfile
from . import cut, editor, speech, stage
from .contract import require, save, load
from .media import run
from .speech import digest, sha

ROOT = editor.ROOT
RUNS = Path("runs")
CLOCK = ZoneInfo("Asia/Kolkata")


def now():
    return datetime.now(CLOCK).isoformat(timespec="seconds")


def register(sub):
    p = sub.add_parser("batch")
    p.add_argument("--count", type=int, choices=(1, 3, 5, 10), default=3)
    p.add_argument(
        "--profile", choices=list(load(ROOT / "profiles.json")), default="daily"
    )
    source = p.add_mutually_exclusive_group()
    source.add_argument("--stories", type=Path)
    source.add_argument("--writer-model", type=Path)
    p.add_argument("--reference", type=Path)
    p.add_argument("--provider", choices=("kokoro", "flite"), default="kokoro")
    p.add_argument("--id")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--plan-only", action="store_true")
    commands = [p]
    for cmd in ["resume", "repair"]:
        q = sub.add_parser(cmd)
        q.add_argument("path", type=Path)
        commands.append(q)
    for q in commands:
        q.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
        q.add_argument("--retries", type=int, choices=range(4), default=1)
    p = sub.add_parser("analytics")
    p.add_argument("path", type=Path, nargs="?")


def archive(folder, files, target):
    temp = target.with_suffix(".tmp.zip")
    with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED, compresslevel=2) as z:
        for f in sorted(files):
            require(f.is_file() and not f.is_symlink(), "unsafe or missing file")
            z.write(f, f.relative_to(folder))
    with zipfile.ZipFile(temp) as z:
        require(z.testzip() is None, "archive corrupt")
    temp.replace(target)


def journal(slot, stage, status, **info):
    with (slot / "events.jsonl").open("a") as fh:
        print(json.dumps(dict(time=now(), stage=stage, status=status, **info)), file=fh)


def checkpoint(slot, state, name, inputs, outputs, action, retries):
    key = digest(inputs)
    record = state.get(name, {})
    if record.get("key") == key and all(
        (slot / f).is_file() and sha(slot / f) == record["files"].get(f)
        for f in outputs
    ):
        journal(slot, name, "cached")
        return
    for attempt in range(retries + 1):
        start = time.monotonic()
        try:
            action()
            hashes = {f: sha(slot / f) for f in outputs}
            state[name] = dict(key=key, files=hashes)
            save(slot / "state.json", state)
            journal(
                slot,
                name,
                "done",
                seconds=round(time.monotonic() - start, 3),
                attempt=attempt,
            )
            return
        except Exception as exc:
            journal(slot, name, "error", attempt=attempt, reason=str(exc))
            if attempt == retries or isinstance(
                exc, (ValueError, FileNotFoundError, ImportError)
            ):
                raise
            time.sleep(0.2 * (attempt + 1))


PACKAGE = (
    "story.json",
    "script.txt",
    "renderer.json",
    "takes.json",
    "timeline.json",
    "metadata.json",
    "technical.json",
    "qa.json",
    "cover.png",
    "provenance.json",
)


def episode(slot, story, config, model, used, retries):
    final = slot / "final_video.mp4"
    state = load(slot / "state.json") if (slot / "state.json").exists() else {}
    if final.exists():
        report = load(slot / "technical.json")
        require(
            sha(final) == report["sha256"] and state["story"] == digest(story),
            "protected release changed",
        )
        require(
            all(
                sha(slot / f) == state["release"][f] for f in (*PACKAGE, "result.json")
            ),
            "verified package changed, restore backup",
        )
        return load(slot / "result.json")
    editor.validate(story)
    state["story"] = digest(story)
    rows = story["messages"]
    (slot / "assets").mkdir(exist_ok=True)
    save(slot / "renderer.json", rows)
    (slot / "script.txt").write_text(
        "".join(
            f"{story['characters'][r['speaker']]['name']}  {r['text']}\n" for r in rows
        )
    )

    def step(name, inputs, outputs, action):
        checkpoint(slot, state, name, inputs, outputs, action, retries)

    def speak():
        save(slot / "takes.json", speech.prepare(slot, RUNS / "cache", story, model))

    step(
        "voices",
        [rows, story["characters"], model, sha(speech.__file__)],
        ["takes.json"] + [f"voiceovers/{n + 1:03}.wav" for n in range(len(rows))],
        speak,
    )
    takes = load(slot / "takes.json")
    timeline = cut.timing(story, takes, config["fps"])
    save(slot / "timeline.json", timeline)
    theme = config["theme"]
    images = [e["image"] for e in timeline["events"] if "image" in e]
    if config["background"] == "skyline":
        images.append("assets/sky.png")

    def draw():
        for i, r in enumerate(rows, 1):
            if "card" in r:
                stage.evidence(slot / f"assets/{i:03}.png", r["card"], theme)
        if config["background"] == "skyline":
            stage.panorama(slot / "assets/sky.png", theme, digest(story))

    ui = [
        sha(stage.__file__),
        sha(ROOT / "shorts/visual.py"),
        sha(ROOT / "ui/ispoof/chat.css"),
        sha(stage.font(46).path),
    ]
    step("art", [ui, config, story], images, draw)
    source = dict(
        background=config["background"],
        art=state["art"]["files"],
        model=model,
        sound="Original message sweeps and impact",
        chat="iSpoof adaptation, Apache-2.0",
    )
    if config["background"] == "footage":
        game = story["gameplay"]
        source.update(
            gameplay=cut.check_game(game, timeline, used),
            rights=game["rights"],
            file=sha(game["path"]),
        )
    bed = None
    if "music" in story:
        music = story["music"]
        bed = Path(music["path"]).resolve()
        require(music["rights"].strip() and bed.is_file(), "music rights or file")
        source.update(music=sha(bed), music_rights=music["rights"])
    save(slot / "provenance.json", source)
    codec = [
        sha(cut.__file__),
        sha(ROOT / "shorts/media.py"),
        run("ffmpeg", "-version").decode().splitlines()[0],
    ]
    step(
        "mix",
        [codec, timeline, takes, source.get("music")],
        ["mix.wav"],
        lambda: cut.mix(slot, timeline, slot / "mix.wav", bed),
    )
    review = slot / "review.mp4"

    def render():
        with tempfile.TemporaryDirectory(dir=slot) as d:
            out = Path(d) / "candidate.mp4"
            cut.encode(slot, story, timeline, config, slot / "mix.wav", out)
            out.replace(review)

    step(
        "render",
        [story, config, ui, codec, timeline, source, sha(slot / "mix.wav")],
        ["review.mp4"],
        render,
    )

    def inspect():
        report = cut.verify(slot, review, timeline)
        save(slot / "technical.json", report)
        run(
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-ss",
            "0.5",
            "-i",
            review,
            "-frames:v",
            1,
            slot / "cover.png",
        )

    step(
        "inspect",
        [sha(review), timeline, codec, takes],
        ["technical.json", "cover.png"],
        inspect,
    )
    tech = load(slot / "technical.json")
    evaluation = slot / "review.json"
    assessment = load(evaluation) if evaluation.exists() else None
    stale = assessment and assessment.get("sha256") != tech["sha256"]
    score = editor.editorial(None if stale else assessment, tech, model["provider"])
    status = score["status"]
    save(
        slot / "qa.json",
        dict(
            **score,
            stale_review=bool(stale),
            checks=editor.critique(story, timeline),
            technical=tech,
        ),
    )
    save(
        slot / "metadata.json",
        dict(
            **editor.metadata(story),
            status=status,
            seconds=tech["duration"],
            profile=config,
        ),
    )
    result = dict(
        slot=slot.name,
        status=status,
        sha256=tech["sha256"],
        duration=tech["duration"],
        gameplay=source.get("gameplay"),
        score=score["total"],
        assets=source,
    )
    save(slot / "result.json", result)
    if status == "VERIFIED":
        state["release"] = {f: sha(slot / f) for f in (*PACKAGE, "result.json")}
    save(slot / "state.json", state)
    if status == "VERIFIED":
        with tempfile.TemporaryDirectory(dir=slot) as d:
            export = Path(d) / "verified.mp4"
            shutil.copyfile(review, export)
            os.link(export, final)
    return result


def analytics(path, history):
    dest = RUNS / "performance.json"
    rows = load(dest) if dest.exists() else []
    require(isinstance(rows, list), "invalid analytics history")
    genres = {h["id"]: h.get("genre", "legacy") for h in history}
    if path:
        supplied = load(path)
        require(isinstance(supplied, list), "supply an array")
        for row in supplied:
            require(
                row["id"] in genres
                and type(row["views"]) is int
                and row["views"] >= 0
                and type(row["average_percent_viewed"]) in (int, float)
                and 0 <= row["average_percent_viewed"] <= 1000,
                "invalid performance record",
            )
            if row not in rows:
                rows.append(row)
        save(dest, rows)
    groups = {}
    for ident, r in {r["id"]: r for r in rows}.items():
        groups.setdefault(genres[ident], []).append(r["average_percent_viewed"])
    return {
        g: dict(episodes=len(v), mean_percent_viewed=sum(v) / len(v))
        for g, v in groups.items()
    }


def launch(args, history):
    name = args.id or "V4_" + now()[:10]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,75}", name), "unsafe id")
    batch = RUNS / name
    if not args.id:
        i = 2
        while batch.exists():
            batch = RUNS / f"{name}_{i}"
            i += 1
    require(not batch.exists(), "batch exists, use resume")
    config = load(ROOT / "profiles.json")[args.profile]
    ref = load(args.reference) if args.reference else load(ROOT / "docs/reference.json")
    seed = args.seed or batch.name
    if args.writer_model:
        from .writer import develop, local_author

        require(args.provider == "kokoro", "writer template uses Kokoro")
        pool = develop(
            local_author(args.writer_model),
            args.count,
            history,
            seed,
            analytics(None, history),
            ref,
        )
    else:
        pool = (
            load(args.stories)
            if args.stories
            else list(editor.pitch(seed, args.provider))
        )
    require(isinstance(pool, list), "story pool must be an array")
    stories, log = editor.select(pool, args.count, history, seed)
    require(stories, "no eligible stories, provide fresh drafts with --stories")
    batch.mkdir()
    save(batch / "reference.json", ref)
    save(batch / "selection.json", log)
    save(batch / "analysis.json", analytics(None, history))
    save(
        batch / "batch.json",
        dict(
            count=args.count,
            selected=len(stories),
            date=now(),
            seed=seed,
            provider=args.provider,
            profile=args.profile,
            config=config,
            prior=len(history),
        ),
    )
    for i, s in enumerate(stories, 1):
        slot = batch / f"VIDEO_{i:02}"
        slot.mkdir()
        save(slot / "story.json", s)
    return batch


def produce(args):
    RUNS.mkdir(exist_ok=True)
    with (RUNS / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = RUNS / "production_history.json"
        history = editor.memory(path)
        if args.command == "analytics":
            return analytics(args.path, history)
        batch = launch(args, history) if args.command == "batch" else args.path
        require(batch.resolve().parent == RUNS.resolve(), "expected a runs/ batch")
        manifest = load(batch / "batch.json")
        slots = [batch / f"VIDEO_{n + 1:02}" for n in range(manifest["selected"])]
        require(
            shutil.disk_usage(batch).free > args.jobs * 300 * 1024**2,
            "free 300 MiB per worker",
        )
        config = manifest["config"]
        require(
            config.get("fps") in (30, 60)
            and config.get("background") in ("skyline", "clean", "footage"),
            "profile",
        )
        require(
            len(slots) > 0 and len(slots) <= manifest["count"] <= 10,
            "invalid slot count",
        )
        active = {batch.name + "/" + s.name for s in slots}
        previous = {h["id"]: h for h in history}
        # Keep every sibling reservation visible even when an earlier slot is
        # rewritten. A new draft must never displace its unchanged neighbor.
        reservations = dict(previous)
        used = [
            h["gameplay"]
            for h in history
            if h["id"] not in active and h.get("gameplay")
        ]
        reserved = {
            h["id"]: h["gameplay"]
            for h in history
            if h["id"] in active and h.get("gameplay")
        }
        plan = []
        results = []
        dry = getattr(args, "plan_only", False)
        for i, slot in enumerate(slots):
            ident = batch.name + "/" + slot.name
            try:
                s = load(slot / "story.json")
                editor.validate(s)
                old = previous.get(ident)
                if old and old.get("status") == "VERIFIED":
                    require(
                        (slot / "final_video.mp4").exists()
                        and old.get("story_hash") == digest(s),
                        "protect verified history",
                    )
                if not old or old.get("story_hash") != digest(s):
                    reason = editor.conflict(
                        s, [v for k, v in reservations.items() if k != ident]
                    )
                    require(not reason, reason)
                entry = dict(
                    id=ident,
                    genre=s["genre"],
                    structure={
                        "clue": s["clue"],
                        "speakers": [r["speaker"] for r in s["messages"]],
                        "cards": [
                            i for i, r in enumerate(s["messages"], 1) if "card" in r
                        ],
                    },
                    date=manifest["date"],
                    keys=editor.keys(s),
                    cast=s["characters"],
                    story_hash=digest(s),
                    status="PLANNED",
                )
                if old:
                    entry["revisions"] = list(old.get("revisions", []))
                    if old.get("story_hash") != entry["story_hash"]:
                        entry["revisions"].append(
                            {k: v for k, v in old.items() if k != "revisions"}
                        )
                    if old.get("gameplay"):
                        entry["gameplay"] = old["gameplay"]
                reservations[ident] = entry
                plan.append(
                    (
                        slot,
                        s,
                        dict(config, theme=s.get("theme", stage.THEMES[i % 3])),
                        entry,
                    )
                )
            except Exception as exc:
                results.append(dict(slot=slot.name, status="BLOCKED", reason=str(exc)))

        # Persist selections before the first expensive operation so a crash
        # cannot let another batch reuse a pending story.
        for _, _, _, entry in plan:
            old = previous.get(entry["id"])
            if not old:
                history.append(dict(entry))
                previous[entry["id"]] = history[-1]
            elif old.get("story_hash") != entry["story_hash"]:
                old.clear()
                old.update(entry)
        save(path, history)

        def work(item):
            slot, s, c, entry = item
            if dry:
                return dict(slot=slot.name, status="PLANNED")
            try:
                result = episode(
                    slot,
                    s,
                    c,
                    {"provider": manifest["provider"]}
                    if (slot / "final_video.mp4").exists()
                    else speech.identity(manifest["provider"]),
                    used + [v for k, v in reserved.items() if k != entry["id"]],
                    args.retries,
                )
                if result.get("gameplay"):
                    used.append(result["gameplay"])
                return result
            except Exception as exc:
                if slot.is_dir():
                    journal(slot, "slot", "error", reason=str(exc))
                return dict(slot=slot.name, status="BLOCKED", reason=str(exc))

        workers = 1 if config["background"] == "footage" else args.jobs
        with ThreadPoolExecutor(workers) as executor:
            for (_, _, _, entry), result in zip(plan, executor.map(work, plan)):
                results.append(result)
                ident = entry["id"]
                old = previous.get(ident)
                if old and old.get("status") == "VERIFIED":
                    continue
                entry.update(result)
                if not entry.get("gameplay"):
                    entry.pop("gameplay", None)
                if old:
                    if "gameplay" not in entry and old.get("gameplay"):
                        entry["gameplay"] = old["gameplay"]
                    old.clear()
                    old.update(entry)
                else:
                    history.append(entry)
                save(path, history)
        save(batch / "history.json", history)
        missing = manifest["count"] - len(slots)
        report = dict(
            batch=str(batch),
            results=sorted(results, key=lambda r: r["slot"]),
            shortfall=missing,
            complete=not missing and all(r["status"] != "BLOCKED" for r in results),
            ready=not missing and all(r["status"] == "VERIFIED" for r in results),
        )
        save(batch / "report.json", report)
        if not dry:
            files = [
                batch / x
                for x in (
                    "report.json",
                    "reference.json",
                    "batch.json",
                    "selection.json",
                    "analysis.json",
                )
            ]
            for r in results:
                if r["status"] not in ("REVIEW", "VERIFIED"):
                    continue
                slot = batch / r["slot"]
                files.extend(
                    slot / x
                    for x in (
                        *PACKAGE,
                        "final_video.mp4"
                        if r["status"] == "VERIFIED"
                        else "review.mp4",
                    )
                )
            archive(batch, files, batch / "delivery.zip")
        return dict(
            batch=str(batch),
            ready=report["ready"],
            complete=report["complete"],
            shortfall=missing,
            results=[
                {k: v for k, v in r.items() if k != "assets"} for r in report["results"]
            ],
        )
