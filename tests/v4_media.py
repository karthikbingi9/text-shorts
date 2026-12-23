"""Test a real local background and ducked music with synthetic inputs only."""

import sys
import tempfile
import wave
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shorts import cut, media
from shorts.contract import RATE, load
from shorts.editor import ROOT


def tone(path, hz, seconds):
    with wave.open(str(path), "wb") as dest:
        dest.setparams((1, 2, RATE, 0, "NONE", ""))
        dest.writeframes((media.sine(hz, seconds) * 6400).astype("<i2").tobytes())


with tempfile.TemporaryDirectory() as d:
    folder = Path(d)
    source = folder / "motion.mp4"
    media.run(
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        "testsrc2=size=720x1280:rate=60:duration=2.5",
        "-threads",
        "2",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        source,
    )
    story = load(ROOT / "examples/story-pool.json")[0]
    story["messages"] = story["messages"][:1]
    game = dict(
        path=str(source),
        source_id="synthetic",
        rights="local test chart",
        start_frame=10,
        native_60_verified=True,
        hud_free=True,
        watermark_free=True,
    )
    story["gameplay"] = game
    event = dict(
        frame=0,
        voice_sample=0,
        voice="speech.wav",
        samples=RATE,
        delivery="dry",
        sfx={"GRAY": 0},
    )
    timeline = dict(fps=60, frames=120, events=[event])
    assert cut.check_game(game, timeline, []) == ["synthetic", 10, 130]
    tone(folder / "speech.wav", 523, 1)
    tone(folder / "music.wav", 96, 2.25)
    mixed = folder / "mix.wav"
    cut.mix(folder, timeline, mixed, folder / "music.wav")
    audio = media.samples(mixed)

    def music_energy(start):
        window = audio[start : start + RATE // 2]
        return abs(np.fft.rfft(window)[48])

    assert music_energy(RATE // 4) < music_energy(5 * RATE // 4) * 0.45
    config = load(ROOT / "profiles.json")["gameplay"]
    out = folder / "clip.mp4"
    cut.encode(folder, story, timeline, dict(config, theme="lagoon"), mixed, out)
    report = media.inspect(out, 120, test=True)
    assert report["mix_in_range"]
    print(report)
