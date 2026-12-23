"""Opt-in, disposable 60 fps integration test. Requires FFmpeg with libflite."""

import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shorts import factory, speech
from shorts.contract import load


def execute(*argv):
    parser = argparse.ArgumentParser()
    factory.register(parser.add_subparsers(dest="command"))
    return factory.produce(parser.parse_args(argv))


with tempfile.TemporaryDirectory() as d:
    factory.RUNS = Path(d) / "runs"
    result = execute(
        "batch",
        "--id",
        "test",
        "--count",
        "1",
        "--profile",
        "smooth",
        "--seed",
        "44",
        "--provider",
        "flite",
    )
    print(result, flush=True)
    batch = Path(result["batch"])
    slot = batch / "VIDEO_01"
    assert result["results"][0]["status"] == "REVIEW"
    assert load(slot / "timeline.json")["fps"] == 60
    candidate = slot / "review.mp4"
    expected = speech.sha(candidate)
    candidate.write_bytes(b"damaged")
    repaired = execute("repair", str(batch))
    assert repaired["results"][0]["status"] == "REVIEW", repaired
    assert speech.sha(candidate) == expected
    modified = candidate.stat().st_mtime_ns
    resumed = execute("resume", str(batch))
    assert resumed["complete"] and not resumed["ready"]
    assert candidate.stat().st_mtime_ns == modified
    assert not (slot / "final_video.mp4").exists()
    print(load(slot / "technical.json"))
