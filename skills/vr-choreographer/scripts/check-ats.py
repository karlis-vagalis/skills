#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "typer",
# ]
# ///
"""Read-only checks of observed Audio Trip fields and approximate hand trajectories."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated

import typer


class InputError(ValueError):
    """The input cannot be interpreted under the checker's documented contract."""


def obj(value: object, path: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise InputError(f"{path}: expected an object")
    return value


def array(value: object, path: str) -> list[object]:
    if not isinstance(value, list):
        raise InputError(f"{path}: expected an array")
    return value


def integer(value: object, path: str) -> int:
    if type(value) is not int:
        raise InputError(f"{path}: expected an integer, not a boolean or string")
    return value


def number(value: object, path: str) -> float:
    if type(value) not in (int, float):
        raise InputError(f"{path}: expected a finite number")
    try:
        result = float(value)
    except OverflowError as error:
        raise InputError(f"{path}: number is too large") from error
    if not math.isfinite(result):
        raise InputError(f"{path}: expected a finite number")
    return result


def text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{path}: expected nonempty text")
    return value


def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in items:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def finite_tree(value: object) -> None:
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError("nonfinite JSON number")
    if isinstance(value, dict):
        for child in value.values():
            finite_tree(child)
    elif isinstance(value, list):
        for child in value:
            finite_tree(child)


def parse_beat(value: object, path: str) -> Fraction:
    value = obj(value, path)
    whole = integer(value.get("beat"), f"{path}.beat")
    numerator = integer(value.get("numerator"), f"{path}.numerator")
    denominator = integer(value.get("denominator"), f"{path}.denominator")
    if (
        denominator <= 0
        or not 0 <= numerator < denominator
        or math.gcd(numerator, denominator) != 1
    ):
        raise InputError(
            f"{path}: require a reduced proper fraction with positive denominator"
        )
    return Fraction(whole) + Fraction(numerator, denominator)


@dataclass(frozen=True)
class Position:
    x: float
    y: float
    z: float

    @classmethod
    def parse(cls, value: object, path: str) -> Position:
        value = obj(value, path)
        return cls(
            *(number(value.get(axis), f"{path}.{axis}") for axis in ("x", "y", "z"))
        )

    def plus(self, other: Position) -> Position:
        return Position(
            *(
                number(a + b, "absolute ribbon position")
                for a, b in zip(self.values(), other.values())
            )
        )

    def values(self) -> tuple[float, float, float]:
        return self.x, self.y, self.z


@dataclass(frozen=True)
class Knot:
    beat: Fraction
    position: Position
    event: int


@dataclass(frozen=True)
class Event:
    index: int
    kind: int
    beat: Fraction
    points: tuple[Knot, ...]  # Empty for barriers; orientation vectors are not paths.

    @property
    def hand(self) -> str | None:
        return None if self.kind == 0 else "left" if self.kind % 2 else "right"

    @property
    def end(self) -> Fraction:
        return self.points[-1].beat if self.points else self.beat

    @classmethod
    def parse(cls, value: object, index: int, path: str) -> Event:
        value = obj(value, path)
        kind = integer(value.get("type"), f"{path}.type")
        if kind not in range(9):
            raise InputError(
                f"{path}.type: unsupported type {kind}; known range is 0–8"
            )
        beat = parse_beat(value.get("time"), f"{path}.time")
        position = Position.parse(value.get("position"), f"{path}.position")
        if type(value.get("hasGuide")) is not bool:
            raise InputError(f"{path}.hasGuide: expected a boolean")
        division = integer(value.get("beatDivision"), f"{path}.beatDivision")
        if division <= 0:
            raise InputError(f"{path}.beatDivision: require a positive integer")
        offsets = tuple(
            Position.parse(p, f"{path}.subPositions[{i}]")
            for i, p in enumerate(
                array(value.get("subPositions"), f"{path}.subPositions")
            )
        )
        if kind in (3, 4):
            if len(offsets) < 2 or offsets[0] != Position(0, 0, 0):
                raise InputError(
                    f"{path}: ribbon needs at least two offsets, starting at zero"
                )
            points = tuple(
                Knot(beat + Fraction(i, division), position.plus(p), index)
                for i, p in enumerate(offsets)
            )
        else:
            points = () if kind == 0 else (Knot(beat, position, index),)
        if kind in (5, 6, 7, 8) and not offsets:
            raise InputError(
                f"{path}: drum/directional orientation subPositions are missing"
            )
        return cls(index, kind, beat, points)


@dataclass(frozen=True)
class Chart:
    index: int
    name: str
    events: tuple[Event, ...]

    def lane(self, hand: str) -> list[Event]:
        return sorted(
            (e for e in self.events if e.hand == hand), key=lambda e: (e.beat, e.index)
        )


@dataclass(frozen=True)
class Song:
    filename: str
    end: float
    tempos: tuple[tuple[float, float], ...]
    charts: tuple[Chart, ...]

    @classmethod
    def read(cls, path: Path) -> Song:
        def reject_constant(token: str) -> object:
            raise InputError(f"nonfinite JSON token: {token}")

        root = json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=pairs,
            parse_constant=reject_constant,
        )
        finite_tree(root)
        root = obj(root, "song")
        metadata = obj(root.get("metadata"), "metadata")
        filename = text(metadata.get("songFilename"), "metadata.songFilename")
        end = number(
            metadata.get("songEndTimeInSeconds"), "metadata.songEndTimeInSeconds"
        )
        if end <= 0:
            raise InputError(
                "metadata.songEndTimeInSeconds: require a positive duration"
            )
        tempos = []
        for i, raw in enumerate(
            array(metadata.get("tempoSections"), "metadata.tempoSections")
        ):
            tempo = obj(raw, f"metadata.tempoSections[{i}]")
            start = number(tempo.get("startTimeInSeconds"), "tempo start")
            bpm = number(tempo.get("beatsPerMinute"), "tempo BPM")
            if start < 0 or bpm <= 0 or (tempos and start <= tempos[-1][0]):
                raise InputError(
                    "tempo sections require positive BPM and increasing nonnegative starts"
                )
            tempos.append((start, bpm))
        if not tempos:
            raise InputError("metadata.tempoSections: require at least one section")
        charts = []
        container = obj(root.get("choreographies"), "choreographies")
        for i, raw in enumerate(array(container.get("list"), "choreographies.list")):
            chart = obj(raw, f"choreographies.list[{i}]")
            header = obj(chart.get("header"), "choreography header")
            name = text(header.get("name"), "choreography name")
            if (
                "spawnAheadTime" in header
                and parse_beat(header["spawnAheadTime"], "spawnAheadTime") <= 0
            ):
                raise InputError("spawnAheadTime: require positive beats")
            if "gemSpeed" in header and number(header["gemSpeed"], "gemSpeed") <= 0:
                raise InputError("gemSpeed: require a positive speed")
            data = obj(chart.get("data"), "choreography data")
            events = tuple(
                Event.parse(e, j, f"choreographies.list[{i}].data.events[{j}]")
                for j, e in enumerate(array(data.get("events"), "events"))
            )
            charts.append(Chart(i, name, events))
        if not charts:
            raise InputError("choreographies.list: no choreographies")
        return cls(filename, end, tuple(tempos), tuple(charts))


class Check(StrEnum):
    structure = "structure"
    timing = "timing"
    transitions = "transitions"
    collisions = "collisions"


def timing_issues(
    chart: Chart, seconds_per_beat: float, zero: float, end: float
) -> list[str]:
    issues = []
    for event in chart.events:
        start = zero + float(event.beat) * seconds_per_beat
        stop = zero + float(event.end) * seconds_per_beat
        if start < 0 or stop > end:
            issues.append(
                f"event {event.index}: interval {start:.6f}–{stop:.6f}s outside 0–{end:.6f}s"
            )
    for hand in ("left", "right"):
        lane = chart.lane(hand)
        for previous, following in pairwise(lane):
            if following.beat <= previous.end:
                issues.append(
                    f"{hand}: events {previous.index}/{following.index} overlap or have no recovery interval"
                )
    return issues


def trajectory(chart: Chart, hand: str) -> list[Knot]:
    return [point for event in chart.lane(hand) for point in event.points]


def transition_issues(
    chart: Chart,
    spb: float,
    max_speed: float,
    max_x: float | None,
    min_y: float | None,
    max_y: float | None,
) -> tuple[list[str], float]:
    issues = []
    peak = 0.0
    for hand in ("left", "right"):
        points = trajectory(chart, hand)
        for p in points:
            x, y, _ = p.position.values()
            if (
                (max_x is not None and abs(x) > max_x)
                or (min_y is not None and y < min_y)
                or (max_y is not None and y > max_y)
            ):
                issues.append(
                    f"{hand} event {p.event}: control point outside supplied reference-coordinate bounds"
                )
        for a, b in pairwise(points):
            speed = math.dist(a.position.values(), b.position.values()) / (
                float(b.beat - a.beat) * spb
            )
            if not math.isfinite(speed):
                raise InputError(
                    "trajectory exceeds the numerical range of the linear model"
                )
            peak = max(peak, speed)
            if speed > max_speed:
                issues.append(
                    f"{hand} events {a.event}/{b.event}: linear speed {speed:.3f}m/s exceeds {max_speed:g}m/s"
                )
    return issues, peak


def at(a: Knot, b: Knot, beat: float) -> tuple[float, float, float]:
    fraction = (beat - float(a.beat)) / float(b.beat - a.beat)
    return tuple(
        x + fraction * (y - x) for x, y in zip(a.position.values(), b.position.values())
    )


def collision_issues(
    chart: Chart, clearance: float, spb: float, zero: float
) -> tuple[list[str], float | None]:
    """Exact closest approach for each overlapping pair of LINEAR segments."""
    left, right = trajectory(chart, "left"), trajectory(chart, "right")
    i = j = 0
    minimum = None
    issues = []
    while i + 1 < len(left) and j + 1 < len(right):
        a, b, c, d = left[i], left[i + 1], right[j], right[j + 1]
        start, stop = (
            max(float(a.beat), float(c.beat)),
            min(float(b.beat), float(d.beat)),
        )
        if stop >= start:
            relative = tuple(x - y for x, y in zip(at(a, b, start), at(c, d, start)))
            finish = tuple(x - y for x, y in zip(at(a, b, stop), at(c, d, stop)))
            change = tuple(y - x for x, y in zip(relative, finish))
            denominator = sum(v * v for v in change)
            fraction = (
                max(
                    0.0,
                    min(
                        1.0, -sum(x * v for x, v in zip(relative, change)) / denominator
                    ),
                )
                if denominator
                else 0.0
            )
            distance = math.hypot(*(x + fraction * v for x, v in zip(relative, change)))
            if not math.isfinite(distance):
                raise InputError(
                    "trajectory exceeds the numerical range of the linear model"
                )
            minimum = distance if minimum is None else min(minimum, distance)
            if distance < clearance:
                time = zero + (start + fraction * (stop - start)) * spb
                issues.append(
                    f"left {a.event}/{b.event}, right {c.event}/{d.event}: candidate {distance:.4f}m clearance at {time:.6f}s (<{clearance:g}m)"
                )
        if b.beat <= d.beat:
            i += 1
        else:
            j += 1
    return issues, minimum


def main(
    file: Annotated[
        Path,
        typer.Argument(
            exists=True, dir_okay=False, readable=True, help="ATS file; never modified."
        ),
    ],
    check: Annotated[
        list[Check] | None,
        typer.Option("--check", help="Repeat to select checks; default: all four."),
    ] = None,
    beat_zero: Annotated[
        float | None,
        typer.Option(
            help="Confirmed audio seconds corresponding to beat zero; required except for structure-only."
        ),
    ] = None,
    audio_duration: Annotated[
        float | None,
        typer.Option(
            help="Externally measured audio duration in seconds; otherwise bounds use metadata only."
        ),
    ] = None,
    audio_root: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            file_okay=False,
            help="Optionally verify the audio reference stays inside this directory and exists.",
        ),
    ] = None,
    max_speed: Annotated[
        float,
        typer.Option(
            help="Review threshold in reference metres/second, not a safety limit."
        ),
    ] = 3.0,
    clearance: Annotated[
        float,
        typer.Option(
            help="Review threshold in reference metres, not controller radius or a safety guarantee."
        ),
    ] = 0.18,
    max_x: Annotated[
        float | None,
        typer.Option(help="Optional maximum absolute reference X, in metres."),
    ] = None,
    min_y: Annotated[
        float | None, typer.Option(help="Optional minimum reference Y, in metres.")
    ] = None,
    max_y: Annotated[
        float | None, typer.Option(help="Optional maximum reference Y, in metres.")
    ] = None,
    json_output: Annotated[
        bool, typer.Option("--json", help="Emit one JSON report on stdout.")
    ] = False,
) -> None:
    """Check structure, timing, movement transitions and linear collision candidates.

    Supports the documented observed ATS subset. Does not certify game import,
    musical fit, body safety, actual splines, barrier/head clearance or calibration.
    Exit: 0 no findings, 1 findings, 2 invalid input/options or unsupported timing.
    """
    selected = list(dict.fromkeys(check or list(Check)))
    try:
        for name, value in (
            ("beat-zero", beat_zero),
            ("audio-duration", audio_duration),
            ("max-speed", max_speed),
            ("clearance", clearance),
            ("max-x", max_x),
            ("min-y", min_y),
            ("max-y", max_y),
        ):
            if value is not None and not math.isfinite(value):
                raise InputError(f"--{name}: require a finite number")
        if (
            max_speed <= 0
            or clearance <= 0
            or (audio_duration is not None and audio_duration <= 0)
            or (max_x is not None and max_x <= 0)
        ):
            raise InputError(
                "speed, clearance, audio duration and max-x must be positive"
            )
        if min_y is not None and max_y is not None and min_y > max_y:
            raise InputError("--min-y cannot exceed --max-y")
        song = Song.read(file)
        needs_clock = selected != [Check.structure]
        if needs_clock and beat_zero is None:
            raise InputError(
                "supply --beat-zero SECONDS after confirming the timing origin; it is not inferred from metadata"
            )
        if needs_clock and (len(song.tempos) != 1 or song.tempos[0][0] != 0):
            raise InputError(
                "timed checks support one constant-tempo section starting at 0 only; tempo changes need verified piecewise conversion"
            )
        zero = beat_zero if beat_zero is not None else 0.0
        spb = 60 / song.tempos[0][1]
        end = min(song.end, audio_duration) if audio_duration is not None else song.end
        reports = []
        for chart in song.charts:
            timing = timing_issues(chart, spb, zero, end) if needs_clock else []
            for choice in selected:
                issues = []
                metrics = {}
                status = "pass"
                if choice == Check.structure:
                    if not chart.events:
                        issues.append("choreography contains no events")
                    if audio_root is not None:
                        reference = (audio_root / song.filename).resolve()
                        if (
                            not reference.is_relative_to(audio_root.resolve())
                            or not reference.is_file()
                        ):
                            issues.append(
                                "audio reference is missing or resolves outside --audio-root"
                            )
                elif choice == Check.timing:
                    issues = timing
                elif timing:
                    status = "skipped"
                    issues = [
                        "fix timing findings before interpreting trajectories",
                        *timing,
                    ]
                elif choice == Check.transitions:
                    issues, peak = transition_issues(
                        chart, spb, max_speed, max_x, min_y, max_y
                    )
                    metrics = {"maximum_linear_speed": peak}
                else:
                    issues, minimum = collision_issues(chart, clearance, spb, zero)
                    metrics = {"minimum_linear_clearance": minimum}
                if issues and status != "skipped":
                    status = "fail"
                reports.append(
                    {
                        "choreography": chart.name,
                        "index": chart.index,
                        "check": choice.value,
                        "status": status,
                        "issues": issues,
                        "metrics": metrics,
                    }
                )
        failed = any(r["status"] != "pass" for r in reports)
        limitations = [
            "Observed structural subset, not a complete official ATS schema.",
            "Timing origin is caller-confirmed; only one constant tempo is supported.",
            "Bounds use metadata unless measured --audio-duration is supplied.",
            "Linear hand-path model includes inferred inter-target travel, not actual motion or game splines.",
            "Barriers, head/arm/body collisions, free hands, comfort, calibration and musical fit are not evaluated.",
        ]
        if json_output:
            typer.echo(
                json.dumps(
                    {
                        "file": str(file),
                        "ok": not failed,
                        "checks": reports,
                        "limitations": limitations,
                    },
                    allow_nan=False,
                )
            )
        else:
            for report in reports:
                typer.echo(
                    f"{report['status'].upper()} {report['check']}: {report['choreography']}"
                )
                for issue in report["issues"][:20]:
                    typer.echo(f"  {issue}")
                if len(report["issues"]) > 20:
                    typer.echo(
                        "  Additional findings omitted here; use --json for all findings."
                    )
            typer.echo("Review aid only: not game, musical or physical validation.")
        raise typer.Exit(1 if failed else 0)
    except (
        InputError,
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        RecursionError,
        ArithmeticError,
    ) as error:
        typer.echo(f"error: {error}", err=True)
        raise typer.Exit(2) from error


if __name__ == "__main__":
    typer.run(main)
