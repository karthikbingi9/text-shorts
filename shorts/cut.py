"""Construct a measured V4 clock, mix, encode and verify the decoded candidate."""

import math
import subprocess
import wave
from pathlib import Path
from fractions import Fraction
import numpy as np
from .contract import RATE, require, wav_length
from .media import level, probe, run, samples, inspect, measure
from .speech import sha
from .stage import stream


def timing(story, takes, fps):
    require(fps in (30, 60), "fps")
    spf = RATE // fps
    rows = story["messages"]
    require(len(rows) == len(takes), "missing dialogue")
    frame = 0
    events = []
    for i, (r, t) in enumerate(zip(rows, takes)):
        who = r["speaker"]
        require(
            t["speaker"] == who
            and t["voice"] == story["characters"][who]["voice"]
            and t["text"] == r.get("spoken", r["text"]),
            "wrong line or voice",
        )
        size = t["samples"]
        require(0 < size <= 8 * RATE, "duration of take")
        fx = {who: frame * spf}
        if (
            i
            and who == "GRAY"
            and r["delivery"] in ("hesitant", "whisper", "confused")
            and i > 2
        ):
            fx["typing"] = (frame - round(0.32 * fps)) * spf
        e = dict(
            frame=frame,
            voice_sample=frame * spf,
            samples=size,
            voice=t["path"],
            delivery=r["delivery"],
            sfx=fx,
            speaker=who,
        )
        if "card" in r:
            when = frame + round(0.65 * size / spf)
            e.update(image=f"assets/{i + 1:03}.png", image_frame=when)
            fx["evidence"] = when * spf
        if i == len(rows) - 1:
            fx["impact"] = frame * spf + size - 480
        events.append(e)
        pause = 0.10 if story["genre"] == "roast" else 0.17
        if i + 2 == len(rows):
            pause = 0.40
        elif i + 1 < len(rows) and rows[i + 1]["delivery"] in ("whisper", "hesitant"):
            pause = 0.32
        if "card" in r:
            pause += 0.28
        hold = max(size / RATE + pause, len(r["text"]) / 20, 0.88)
        require(
            hold - size / RATE <= 1.5, "rewrite or revoice an excessively short take"
        )
        frame += math.ceil(hold * fps)
    frame += math.ceil(1.24 * fps)
    # A short draft can afford a few extra reading frames per turn.
    # Never pad out a genuinely underwritten script.
    deficit = 25 * fps - frame
    if 0 < deficit <= len(events) * round(0.24 * fps):
        for i, e in enumerate(events):
            delta = i * deficit // len(events)
            e["frame"] += delta
            e["voice_sample"] += delta * spf
            if "image_frame" in e:
                e["image_frame"] += delta
            for name in e["sfx"]:
                e["sfx"][name] += delta * spf
        frame += deficit
    require(
        25 * fps <= frame <= 60 * fps,
        f"{frame / fps:.2f}s outside 25–60s, revise the exchange",
    )
    return dict(events=events, fps=fps, frames=frame, sample_rate=RATE)


def read_voice(slot, event):
    path = slot / event["voice"]
    require(wav_length(path) == event["samples"], "stale WAV length")
    with wave.open(str(path), "rb") as f:
        pcm = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("f") / 32768
    require(
        np.max(abs(pcm)) < 0.99996 and np.mean(abs(pcm) > 0.004) > 0.045,
        "silent or clipped take",
    )
    return pcm


def mix(slot, cut, out, bed=None):
    size = cut["frames"] * (RATE // cut["fps"])
    track = np.zeros(size, dtype="f")
    duck = np.ones(size, dtype="f")
    for e in cut["events"]:
        voice = read_voice(slot, e)
        at = e["voice_sample"]
        end = at + len(voice)
        track[at:end] = level(voice, -20 if e["delivery"] == "whisper" else -17)
        duck[at:end] = 0.25
        for key, pos in e["sfx"].items():
            freq, duration, gain = {
                "GRAY": (620, 0.082, 0.065),
                "BLUE": (910, 0.062, 0.06),
                "typing": (1330, 0.04, 0.022),
                "evidence": (425, 0.18, 0.085),
                "impact": (80, 0.38, 0.16),
            }[key]
            t = np.arange(round(duration * RATE)) / RATE
            bend = -0.36 if key in ("GRAY", "impact") else 0.24
            effect = (
                gain
                * np.sin(2 * np.pi * freq * t * (1 + bend * t / duration))
                * np.exp(-5 * t / duration)
            )
            track[pos : pos + len(t)] += effect
    if bed:
        x = samples(bed, duration=size / RATE)
        require(len(x) >= size, "music too short")
        axis = np.arange(0, size, 480)
        smoothed = np.convolve(duck[axis], np.ones(13) / 13, "same")
        track += level(x[:size], -30) * np.interp(np.arange(size), axis, smoothed)
    track[-2400:] *= np.linspace(1, 0, 2400)
    with wave.open(str(out), "wb") as f:
        f.setparams((2, 2, RATE, 0, "NONE", ""))
        f.writeframes(
            (np.repeat(np.tanh(track * 1.6), 2) * 29200).astype("<i2").tobytes()
        )


def check_game(game, cut, used):
    require(
        game["rights"].strip()
        and game["hud_free"] is True
        and game["watermark_free"] is True
        and game["native_60_verified"] is True,
        "clearance or visual review",
    )
    source = game["source_id"]
    start = game["start_frame"]
    end = start + cut["frames"]
    require(
        source.strip() and type(start) is int and start >= 0 and cut["fps"] == 60,
        "source or interval",
    )
    for s, a, b in used:
        require(s != source or end <= a or start >= b, "overlapping gameplay")
    path = Path(game["path"]).resolve()
    require(path.is_file(), "missing local footage")
    v, _, duration = probe(path)
    require(
        min(v["width"], v["height"]) >= 720
        and Fraction(v["avg_frame_rate"]) == 60
        and Fraction(v["r_frame_rate"]) == 60
        and duration * 60 + 0.01 >= end,
        "gameplay format",
    )
    preview = run(
        "ffmpeg",
        "-v",
        "error",
        "-ss",
        start / 60,
        "-i",
        path,
        "-frames:v",
        cut["frames"],
        "-vf",
        "scale=72:128:force_original_aspect_ratio=increase,crop=72:128,format=gray",
        "-f",
        "rawvideo",
        "-",
    )
    a = np.frombuffer(preview, "uint8").reshape(-1, 128, 72)
    require(len(a) == cut["frames"], "short source")
    # A persistent bright graphic over moving footage warrants manual review.
    corners = np.concatenate(
        [a[:, :18, :16], a[:, :18, -16:], a[:, -18:, :16], a[:, -18:, -16:]], axis=1
    )
    require(
        ((corners.min(axis=0) > 208) & (corners.std(axis=0) < 3)).sum() < 14,
        "possible static corner mark, inspect or select another interval",
    )
    motion = np.abs(np.diff(a.astype("i2"), axis=0)).mean(axis=(1, 2))
    require(
        (motion < 0.1).mean() < 0.15 and np.percentile(motion, 99) < 48,
        "stalled or distracting motion",
    )
    return [source, start, end]


def encode(slot, story, cut, config, mixed, out):
    fps = cut["fps"]
    source = config["background"]
    if source == "skyline":
        # Advance one pixel per frame, independent of encoder buffering.
        bg = ["-framerate", fps, "-i", slot / "assets/sky.png"]
        vf = f"loop=loop=-1:size=1:start=0,setpts=N/({fps}*TB),crop=1080:1920:n*30/{fps}:0"
    elif source == "clean":
        bg = ["-f", "lavfi", "-i", f"color=c=0x080913:s=1080x1920:r={fps}"]
        vf = "null"
    else:
        game = story["gameplay"]
        bg = ["-ss", game["start_frame"] / 60, "-i", Path(game["path"]).resolve()]
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    loud, peak = measure(mixed)
    gain = min(-14 - loud, -1.8 - peak)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-y",
        "-filter_complex_threads",
        2,
        *bg,
        "-f",
        "image2pipe",
        "-framerate",
        fps,
        "-vcodec",
        "png",
        "-i",
        "pipe:0",
        "-i",
        mixed,
        "-filter_complex",
        f"[0:v]{vf},setsar=1,setpts=PTS-STARTPTS[bg];[bg][1:v]overlay=68:236:shortest=1:format=yuv420[v]",
        "-map",
        "[v]",
        "-map",
        "2:a",
        "-t",
        cut["frames"] / fps,
        "-c:v",
        "libx264",
        "-threads",
        config["threads"],
        "-preset",
        config["preset"],
        "-crf",
        18,
        "-pix_fmt",
        "yuv420p",
        "-fps_mode",
        "cfr",
        "-r",
        fps,
        "-af",
        f"volume={gain}dB",
        "-ar",
        RATE,
        "-ac",
        2,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        out,
    ]
    with subprocess.Popen(list(map(str, cmd)), stdin=subprocess.PIPE) as proc:
        try:
            stream(slot, story, cut, config["theme"], proc.stdin)
        finally:
            proc.stdin.close()
        require(proc.wait() == 0, "encode failed")


def verify(slot, path, cut):
    report = inspect(path, cut["frames"], fps=cut["fps"], limits=(25, 60))
    require(report["mix_in_range"], "loudness or peak out of range")
    raw = run(
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-an",
        "-vf",
        "scale=54:96,format=gray",
        "-f",
        "rawvideo",
        "-",
    )
    frames = np.frombuffer(raw, "uint8").reshape(-1, 96, 54)
    require(
        len(frames) == cut["frames"] and np.all(frames.std(axis=(1, 2)) > 4),
        "blank video",
    )
    audio = samples(path)
    scores = []
    for event in cut["events"]:
        voice = read_voice(slot, event)
        start = event["voice_sample"]
        signal = audio[start : start + len(voice)]
        norm = np.linalg.norm(signal) * np.linalg.norm(voice)
        score = float(signal @ voice / norm) if norm > 0 else 0
        require(score > 0.60, f"missing or misaligned speech at {start / RATE:.2f}s")
        scores.append(round(score, 3))
    report.update(correlation_by_line=scores, sha256=sha(path))
    return report
