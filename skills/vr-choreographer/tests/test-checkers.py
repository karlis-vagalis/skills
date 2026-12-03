#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "hypothesis",
# ]
# ///
"""Black-box CLI tests using synthetic ATS data, not game exports or music."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import wave
from fractions import Fraction
from pathlib import Path

_property_storage = tempfile.TemporaryDirectory(prefix="ats-checker-properties-")
os.environ.setdefault("HYPOTHESIS_STORAGE_DIRECTORY", _property_storage.name)

from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
UV = shutil.which("uv")
assert UV is not None, "uv is required"


def beat(value: Fraction | int) -> dict[str, int]:
    value = Fraction(value)
    whole = value.numerator // value.denominator
    rest = value - whole
    return {"beat": whole, "numerator": rest.numerator, "denominator": rest.denominator}


def event(kind: int, time: Fraction | int, x: float, y: float = 1.0) -> dict:
    return {
        "type": kind,
        "time": beat(time),
        "position": {"x": x, "y": y, "z": 0},
        "hasGuide": False,
        "beatDivision": 1,
        "subPositions": [],
        "broadcastEventID": 0,
    }


def fixture() -> dict:
    return {
        "metadata": {
            "songFilename": "test.wav",
            "songEndTimeInSeconds": 10.0,
            "tempoSections": [{"startTimeInSeconds": 0.0, "beatsPerMinute": 120.0}],
        },
        "choreographies": {
            "list": [
                {
                    "header": {
                        "name": "Synthetic",
                        "spawnAheadTime": beat(8),
                        "gemSpeed": 20.0,
                    },
                    "data": {
                        "events": [
                            event(1, 0, -0.4),
                            event(2, 0, 0.4),
                            event(1, 4, -0.4),
                            event(2, 4, 0.4),
                        ]
                    },
                }
            ]
        },
        "unknown_preserved_field": {"description": "Not interpreted by these checkers"},
    }


class CheckerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="ats-checker-test-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.file = self.directory / "synthetic.ats"
        self.document = fixture()

    def run_cli(
        self,
        *args: str,
        script: str = "check-ats.py",
        raw: str | None = None,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        self.file.write_text(raw if raw is not None else json.dumps(self.document))
        before = hashlib.sha256(self.file.read_bytes()).digest()
        result = subprocess.run(
            [
                UV,
                "run",
                "--offline",
                "--script",
                str(ROOT / "scripts" / script),
                str(self.file),
                *args,
            ],
            cwd=self.directory,
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
            env=env,
        )
        self.assertEqual(
            hashlib.sha256(self.file.read_bytes()).digest(),
            before,
            "checker modified its input",
        )
        self.assertNotIn("Traceback", result.stderr)
        return result

    def data(self) -> list[dict]:
        return self.document["choreographies"]["list"][0]["data"]["events"]

    def test_all_checks_and_repeated_runs(self) -> None:
        first = self.run_cli("--beat-zero", "0", "--json")
        second = self.run_cli("--beat-zero", "0", "--json")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        report = json.loads(first.stdout)
        self.assertTrue(report["ok"])
        self.assertEqual(
            {r["check"] for r in report["checks"]},
            {"structure", "timing", "transitions", "collisions"},
        )

    def test_structure_does_not_need_timing_origin(self) -> None:
        self.assertEqual(self.run_cli("--check", "structure").returncode, 0)

    def test_timing_origin_is_not_guessed(self) -> None:
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("--beat-zero", result.stderr)

    def test_duplicate_keys_nonfinite_and_noncanonical_beats(self) -> None:
        invalid = [
            ('{"metadata":{},"metadata":{}}', "duplicate"),
            (json.dumps(self.document).replace("10.0", "NaN", 1), "nonfinite"),
            (json.dumps(self.document).replace("10.0", "1e309", 1), "nonfinite"),
        ]
        for raw, message in invalid:
            with self.subTest(message=message, raw=raw[:30]):
                result = self.run_cli("--check", "structure", raw=raw)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
        self.data()[0]["time"]["denominator"] = 2
        self.assertEqual(self.run_cli("--check", "structure").returncode, 2)

    def test_boolean_is_not_a_beat_integer(self) -> None:
        self.data()[0]["time"]["beat"] = True
        self.assertEqual(self.run_cli("--check", "structure").returncode, 2)

    def test_unknown_type_and_empty_ribbon_are_rejected(self) -> None:
        for kind in (9, 3):
            with self.subTest(kind=kind):
                self.document = fixture()
                self.data()[0]["type"] = kind
                self.assertEqual(self.run_cli("--check", "structure").returncode, 2)

    def test_ribbon_endpoint_is_checked_against_audio(self) -> None:
        self.document["metadata"]["songEndTimeInSeconds"] = 0.75
        ribbon = self.data()[0]
        ribbon["type"] = 3
        ribbon["subPositions"] = [
            {"x": 0, "y": 0, "z": 0},
            {"x": 0.1, "y": 0.1, "z": 0},
            {"x": 0.2, "y": 0, "z": 0},
        ]
        self.document["choreographies"]["list"][0]["data"]["events"] = [ribbon]
        result = self.run_cli("--check", "timing", "--beat-zero", "0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("outside", result.stdout)

    def test_same_hand_overlap_and_dependent_checks(self) -> None:
        ribbon = self.data()[0]
        ribbon["type"] = 3
        ribbon["subPositions"] = [{"x": 0, "y": 0, "z": 0}] * 6
        result = self.run_cli("--beat-zero", "0", "--json")
        self.assertEqual(result.returncode, 1)
        statuses = {
            c["check"]: c["status"] for c in json.loads(result.stdout)["checks"]
        }
        self.assertEqual(statuses["timing"], "fail")
        self.assertEqual(statuses["collisions"], "skipped")

    def test_measured_duration_and_speed_and_supplied_bounds(self) -> None:
        for args in [
            ("--check", "timing", "--audio-duration", "1"),
            ("--check", "transitions", "--max-x", ".2"),
        ]:
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(*args, "--beat-zero", "0").returncode, 1)
        self.data()[2]["position"]["x"] = 8.0
        self.assertEqual(
            self.run_cli("--check", "transitions", "--beat-zero", "0").returncode, 1
        )

    def test_continuous_collision_between_very_close_events(self) -> None:
        self.data()[2]["position"]["x"] = 0.4
        self.data()[3]["position"]["x"] = -0.4
        for item in self.data()[2:]:
            item["time"] = beat(Fraction(1, 1000000))
        result = self.run_cli("--check", "collisions", "--beat-zero", "0", "--json")
        self.assertEqual(result.returncode, 1)
        self.assertAlmostEqual(
            json.loads(result.stdout)["checks"][0]["metrics"][
                "minimum_linear_clearance"
            ],
            0,
        )

    def test_height_separated_crossing_is_not_banned(self) -> None:
        self.data()[2]["position"]["x"] = 0.4
        self.data()[3]["position"]["x"] = -0.4
        for item in self.data():
            item["position"]["y"] = 1.4 if item["type"] == 1 else 0.8
        self.assertEqual(self.run_cli("--beat-zero", "0").returncode, 0)

    def test_barriers_and_orientation_offsets_are_not_hand_paths(self) -> None:
        self.data().append(event(0, 2, 0, 0.4))
        self.data()[-1]["position"]["z"] = 90
        self.data()[0]["type"] = 5
        self.data()[0]["subPositions"] = [{"x": -22.5, "y": -45, "z": 0}]
        self.assertEqual(
            self.run_cli("--beat-zero", "0", "--min-y", ".6").returncode, 0
        )

    def test_tempo_changes_fail_closed_for_timed_checks(self) -> None:
        self.document["metadata"]["tempoSections"].append(
            {"startTimeInSeconds": 2.0, "beatsPerMinute": 130.0}
        )
        self.assertEqual(self.run_cli("--check", "structure").returncode, 0)
        result = self.run_cli("--beat-zero", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("piecewise", result.stderr)

    def test_bad_options(self) -> None:
        for args in [
            ("--max-speed", "nan"),
            ("--clearance", "0"),
            ("--min-y", "2", "--max-y", "1"),
        ]:
            self.assertEqual(self.run_cli("--check", "structure", *args).returncode, 2)

    @settings(max_examples=10, deadline=None)
    @given(
        st.integers(min_value=-25, max_value=25),
        st.integers(min_value=0, max_value=7),
        st.sampled_from([1, 2, 4, 8, 16]),
    )
    def test_translation_and_beat_grid_properties(
        self, shift: int, numerator: int, denominator: int
    ) -> None:
        self.document = fixture()
        offset = Fraction(numerator, denominator)
        for item in self.data():
            item["position"]["x"] += shift / 100
            t = item["time"]
            item["time"] = beat(Fraction(t["beat"]) + offset)
        result = self.run_cli("--beat-zero", "0", "--json")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        metric = next(
            c["metrics"]
            for c in json.loads(result.stdout)["checks"]
            if c["check"] == "collisions"
        )
        self.assertAlmostEqual(metric["minimum_linear_clearance"], 0.8)

    def write_audio(self) -> None:
        with wave.open(str(self.directory / "test.wav"), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(8000)
            audio.writeframes(b"\0\0" * 80000)

    @unittest.skipUnless(
        shutil.which("ffprobe"), "local FFprobe required for real audio probing"
    )
    def test_audio_probe_pcm_duration_and_misleading_extension(self) -> None:
        self.write_audio()
        result = self.run_cli("--json", script="check-ats-audio.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["container"], "wav")
        self.document["metadata"]["songEndTimeInSeconds"] = 11
        self.assertEqual(self.run_cli(script="check-ats-audio.py").returncode, 1)
        self.document["metadata"]["songEndTimeInSeconds"] = 10
        (self.directory / "test.wav").rename(self.directory / "test.ogg")
        self.document["metadata"]["songFilename"] = "test.ogg"
        self.assertEqual(self.run_cli(script="check-ats-audio.py").returncode, 1)

    def test_audio_missing_or_escaping_package(self) -> None:
        for name in ("absent.wav", "../outside.wav"):
            self.document["metadata"]["songFilename"] = name
            result = self.run_cli("--json", script="check-ats-audio.py")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(json.loads(result.stdout)["ok"])

    def test_missing_ffprobe_is_actionable(self) -> None:
        self.write_audio()
        result = self.run_cli(
            script="check-ats-audio.py", env={**os.environ, "PATH": ""}
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("ffprobe is required", result.stderr)


if __name__ == "__main__":
    unittest.main()
