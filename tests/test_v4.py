"""Offline V4 contracts. All mutable state lives outside the workspace."""

import argparse
import json
import subprocess
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path
from unittest.mock import patch
from copy import deepcopy
import numpy as np
from shorts import factory as f, editor as ed, writer, cut, stage, speech
from shorts.contract import load, save, RATE


def args(*argv):
    parser = argparse.ArgumentParser()
    f.register(parser.add_subparsers(dest="command"))
    return parser.parse_args(argv)


class Factory(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.temp = Path(d.name)
        self.runs = self.temp / "runs"
        runs = patch.object(f, "RUNS", self.runs)
        runs.start()
        self.addCleanup(runs.stop)
        self.s = load(ed.ROOT / "examples/story-pool.json")[0]
        self.takes = [
            dict(
                speaker=r["speaker"],
                voice=self.s["characters"][r["speaker"]]["voice"],
                text=r["text"],
                samples=RATE * 3,
                path=f"{i}.wav",
            )
            for i, r in enumerate(self.s["messages"])
        ]

    def test_all_roles_have_routes(self):
        route = (ed.ROOT / "prompts/V4.md").read_text()
        for file in (ed.ROOT / ".agents/skills").glob("*/SKILL.md"):
            self.assertIn("../.agents/skills/" + file.parent.name + "/SKILL.md", route)
            for term in ("Acceptance check", "Recovery", "Calibration"):
                self.assertIn(term, file.read_text())

    def test_formats_and_diversity(self):
        deck = list(ed.pitch(44, "kokoro"))
        self.assertEqual(len(set(s["genre"] for s in deck)), 16)
        self.assertEqual(deck, list(ed.pitch(44, "kokoro")))
        for s in deck:
            ed.validate(s)
            for r in s["messages"]:
                if "card" in r:
                    stage.evidence(self.temp / "card.png", r["card"], "iris")
        selection, log = ed.select(deck, 10, [], 13)
        self.assertEqual(len(selection), 10)
        self.assertEqual(len(log), 16)
        self.assertEqual(len(set(ed.metadata(selection[0])["hashtags"])), 5)

    def test_normalization_and_revisions(self):
        self.assertTrue(
            ed.similar("My boss stole the car!", "The manager swiped a vehicle")
        )
        self.assertFalse(ed.similar("angry door", "taco stand"))
        entry = dict(id="a", keys=ed.keys(self.s))
        self.assertIn(
            "matches a", ed.conflict(self.s, [dict(id="b", keys={}, revisions=[entry])])
        )
        chosen, log = ed.select([self.s, self.s, {}], 2, [], 44)
        self.assertEqual(len(chosen), 1)
        self.assertEqual(sum(bool(item.get("rejection")) for item in log), 2)

    def test_history_never_reset(self):
        path = self.temp / "history.json"
        old = dict(id="V3/one", keys={"premise": ["first"]})
        save(path, [old])
        self.assertEqual(ed.memory(path), [old])
        for obj in (
            {},
            [old, old],
            [dict(old, gameplay=["x", 13, 5])],
            [dict(old, revisions=[{}])],
        ):
            save(path, obj)
            with self.assertRaises(ValueError):
                ed.memory(path)
            self.assertEqual(load(path), obj)

    def test_schema(self):
        for key, value in [
            ("reaction", "??"),
            ("delivery", "none"),
            ("read", True),
            ("reply", 1),
            ("spoken", ""),
            ("text", ""),
            ("card", ["no"]),
        ]:
            bad = deepcopy(self.s)
            bad["messages"][0][key] = value
            with self.assertRaises(ValueError):
                ed.validate(bad)
        self.s["characters"]["GRAY"]["voice"] = self.s["characters"]["BLUE"]["voice"]
        with self.assertRaisesRegex(ValueError, "voice"):
            ed.validate(self.s)

    def test_retime_is_sample_accurate(self):
        for fps in (30, 60):
            first = cut.timing(self.s, self.takes, fps)
            later = deepcopy(self.takes)
            later[3]["samples"] += RATE
            second = cut.timing(self.s, later, fps)
            self.assertEqual(first["frames"] + fps, second["frames"])
            for i, e in enumerate(second["events"]):
                self.assertEqual(e["voice_sample"], e["frame"] * (RATE // fps))
                self.assertEqual(
                    e["frame"], first["events"][i]["frame"] + (fps if i > 3 else 0)
                )
                if "image" in e:
                    self.assertEqual(
                        e["image_frame"] * RATE // fps, e["sfx"]["evidence"]
                    )

    def test_clock_rejects_incomplete_or_stale_takes(self):
        with self.assertRaises(ValueError):
            cut.timing(self.s, self.takes, 24)
        with self.assertRaises(ValueError):
            cut.timing(self.s, self.takes[:-1], 30)
        for field, value in [
            ("samples", 9 * RATE),
            ("samples", 0),
            ("voice", "someone"),
            ("text", "different"),
            ("speaker", "BLUE"),
        ]:
            bad = deepcopy(self.takes)
            bad[0][field] = value
            with self.assertRaises(ValueError):
                cut.timing(self.s, bad, 30)

    def test_silent_or_clipped_audio(self):
        event = dict(voice="take.wav", samples=RATE)
        for value in (32767, -32768, 0):
            with wave.open(str(self.temp / "take.wav"), "wb") as out:
                out.setparams((1, 2, RATE, 0, "NONE", ""))
                out.writeframes(np.full(RATE, value, "<i2").tobytes())
            with self.assertRaisesRegex(ValueError, "silent or clipped"):
                cut.read_voice(self.temp, event)

    def test_overflow_and_spacing(self):
        with self.assertRaises(ValueError):
            stage.evidence(self.temp / "bad.png", ["Too long", "W" * 55], "lagoon")
        rows = self.s["messages"]
        rows[1].update(reply=1, reaction="!!", read=True)
        panel = stage.block(self.temp, rows, 1, {}, "blueberry")
        left, top, right, bottom = panel.getbbox()
        self.assertTrue(
            left > 0 and top > 0 and right < panel.width and bottom < panel.height
        )
        rows[1]["text"] = "W" * 64
        with self.assertRaises(ValueError):
            stage.block(self.temp, rows, 1, {}, "iris")

    def test_clearance_reuse_and_missing_file(self):
        g = dict(
            path=str(self.temp / "game.mp4"),
            source_id="level",
            start_frame=30,
            rights="owned",
            native_60_verified=True,
            hud_free=True,
            watermark_free=True,
        )
        clock = dict(fps=60, frames=600)
        for game, used, reason in [
            (dict(g, watermark_free=False), [], "review"),
            (g, [["level", 0, 31]], "overlapping"),
            (g, [["level", 0, 30]], "missing"),
        ]:
            with self.assertRaisesRegex(ValueError, reason):
                cut.check_game(game, clock, used)

    def test_frozen_source_and_static_marks(self):
        src = self.temp / "test.mp4"
        src.touch()
        g = dict(
            path=str(src),
            source_id="level",
            start_frame=0,
            rights="test",
            native_60_verified=True,
            hud_free=True,
            watermark_free=True,
        )
        video = dict(
            width=1080, height=1920, avg_frame_rate="60/1", r_frame_rate="60/1"
        )
        with patch.object(cut, "probe", return_value=(video, None, 1)):
            for gray, reason in [(0, "stalled"), (255, "static")]:
                with patch.object(
                    cut, "run", return_value=bytes([gray]) * 60 * 128 * 72
                ):
                    with self.assertRaisesRegex(ValueError, reason):
                        cut.check_game(g, dict(fps=60, frames=60), [])

    def test_blank_frame_or_wrong_audio(self):
        path = self.temp / "dummy"
        clock = dict(fps=30, frames=1, events=[dict(voice_sample=0)])
        with (
            patch.object(cut, "inspect", return_value={"mix_in_range": True}),
            patch.object(cut, "run") as raw,
        ):
            raw.return_value = bytes(96 * 54)
            with self.assertRaisesRegex(ValueError, "blank"):
                cut.verify(self.temp, path, clock)
            raw.return_value = bytes([0, 40]) * (96 * 27)
            with (
                patch.object(cut, "samples", return_value=np.zeros(40)),
                patch.object(cut, "read_voice", return_value=np.ones(40)),
            ):
                with self.assertRaisesRegex(ValueError, "misaligned"):
                    cut.verify(self.temp, path, clock)

    def test_corrupt_file(self):
        path = self.temp / "invalid.mp4"
        path.write_bytes(b"garbage")
        with self.assertRaises(subprocess.CalledProcessError):
            cut.verify(self.temp, path, dict(fps=30, frames=750))

    def test_review_requires_real_checks(self):
        tech = dict(sha256="abc", mix_in_range=True)
        review = dict(
            sha256="abc",
            scores=dict(ed.SCORES),
            reasons={k: k for k in ed.SCORES},
            listened=True,
            muted=True,
            sync=True,
            rights=True,
            plot=True,
            original=True,
        )
        for r, p in [
            (None, "kokoro"),
            (review, "flite"),
            (dict(review, listened=False), "kokoro"),
            (dict(review, scores=dict(ed.SCORES, twist=4)), "kokoro"),
        ]:
            self.assertEqual(ed.editorial(r, tech, p)["status"], "REVIEW")
        self.assertEqual(ed.editorial(review, tech, "kokoro")["status"], "VERIFIED")
        with self.assertRaises(ValueError):
            ed.editorial(dict(review, sha256="old"), tech, "kokoro")

    def test_retries_and_checksum_invalidation(self):
        calls = []

        def step():
            calls.append(1)
            if len(calls) == 1:
                raise OSError("interrupted")
            (self.temp / "product").write_bytes(b"ok")

        state = {}

        def run():
            f.checkpoint(self.temp, state, "test", {}, ["product"], step, 1)

        run()
        run()
        self.assertEqual(len(calls), 2)
        (self.temp / "product").write_bytes(b"broken")
        run()
        self.assertEqual(len(calls), 3)

    def test_writer_refuses_path_fields_and_retries(self):
        calls = []

        def generate(prompt, seed):
            calls.append(json.loads(prompt.split("INPUT DATA\n")[1]))
            return dict(self.s, music={"path": "x"}) if len(calls) == 1 else self.s

        pool = writer.develop(generate, 1, [], 10, {}, dict(defaults={"fps": 30}))
        self.assertIn("follow example", calls[1]["feedback"][0])
        self.assertTrue(pool)
        self.assertTrue(all("music" not in item for item in pool))

    def test_batch_sizes_and_reservations(self):
        for count in (1, 3, 5, 10):
            with patch.object(f, "RUNS", self.temp / str(count)):
                r = f.produce(
                    args("batch", "--count", str(count), "--plan-only", "--id", "a")
                )
                self.assertTrue(r["complete"] and not r["ready"])
                self.assertEqual(len(r["results"]), count)
                history = ed.memory(f.RUNS / "production_history.json")
                self.assertEqual(len(history), count)
                other = f.produce(
                    args("batch", "--count", "1", "--plan-only", "--id", "b")
                )
                self.assertIsNone(
                    ed.conflict(
                        load(Path(other["batch"]) / "VIDEO_01/story.json"), history
                    )
                )
                with self.assertRaises(ValueError):
                    f.produce(args("batch", "--plan-only", "--id", "b"))

    def test_failure_isolated(self):
        def one(slot, *unused):
            if slot.name == "VIDEO_01":
                raise OSError("source gone")
            for filename in (*f.PACKAGE, "review.mp4"):
                if filename != "story.json":
                    (slot / filename).write_bytes(b"fixture")
            return dict(slot=slot.name, status="REVIEW")

        with (
            patch.object(f, "episode", one),
            patch.object(speech, "identity", return_value={}),
        ):
            r = f.produce(args("batch", "--count", "3", "--jobs", "2"))
        self.assertFalse(r["complete"])
        self.assertEqual(
            [x["status"] for x in r["results"]], ["BLOCKED", "REVIEW", "REVIEW"]
        )
        with zipfile.ZipFile(Path(r["batch"]) / "delivery.zip") as z:
            self.assertIn("VIDEO_02/review.mp4", z.namelist())
            self.assertNotIn("VIDEO_01/review.mp4", z.namelist())

    def test_analytics_refuses_unknown_or_invented_data(self):
        self.runs.mkdir()
        history = [dict(id="slot", genre="test")]
        self.assertEqual(f.analytics(None, history), {})
        src = self.temp / "metrics.json"
        row = dict(id="slot", views=0, average_percent_viewed=112.5)
        save(src, [dict(row, id="missing")])
        with self.assertRaises(ValueError):
            f.analytics(src, history)
        save(src, [row, row])
        self.assertEqual(
            f.analytics(src, history)["test"],
            dict(episodes=1, mean_percent_viewed=112.5),
        )
        self.assertEqual(load(self.runs / "performance.json"), [row])

    def test_rewrite_cannot_displace_sibling(self):
        r = f.produce(args("batch", "--count", "3", "--id", "three", "--plan-only"))
        batch = Path(r["batch"])
        old = load(batch / "VIDEO_01/story.json")
        save(batch / "VIDEO_01/story.json", load(batch / "VIDEO_02/story.json"))
        resume = args("resume", str(batch))
        resume.plan_only = True
        r = f.produce(resume)
        self.assertEqual(
            [s["status"] for s in r["results"]], ["BLOCKED", "PLANNED", "PLANNED"]
        )
        old["title"] = "a new title"
        save(batch / "VIDEO_01/story.json", old)
        self.assertTrue(f.produce(resume)["complete"])
        ledger = ed.memory(self.runs / "production_history.json")
        self.assertEqual(len(ledger[0]["revisions"]), 1)

    def test_missing_provider_is_recoverable(self):
        with patch.object(speech, "identity", side_effect=FileNotFoundError("models")):
            r = f.produce(args("batch", "--id", "blocked", "--count", "1"))
        self.assertEqual(r["results"][0]["status"], "BLOCKED")
        self.assertTrue((Path(r["batch"]) / "VIDEO_01/story.json").is_file())
        self.assertFalse(r["ready"])

    def test_changed_line_does_not_remake_other_takes(self):
        model = dict(provider="kokoro")
        with patch.object(
            speech, "synth", return_value=np.full(RATE, 4000, dtype="<i2")
        ) as synth:
            first = speech.prepare(self.temp, self.temp / "cache", self.s, model)
            self.s["messages"][-1]["text"] = "Did we sell out?"
            second = speech.prepare(self.temp, self.temp / "cache", self.s, model)
            self.assertEqual(synth.call_count, len(first) + 1)
            self.assertEqual(first[:-1], second[:-1])
            self.assertNotEqual(first[-1]["text"], second[-1]["text"])
