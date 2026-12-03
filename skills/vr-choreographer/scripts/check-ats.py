#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pydantic>=2.14.4",
#     "typer",
# ]
# ///
"""Read-only checks of observed Audio Trip fields and approximate hand trajectories."""

from __future__ import annotations

import json
import math
from enum import StrEnum
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self

import typer
from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StringConstraints,
    TypeAdapter,
    ValidationError,
    field_validator,
    model_validator,
)

type Finite = Annotated[float, Field(strict=True, allow_inf_nan=False)]
type Positive = Annotated[Finite, Field(gt=0)]
type Nonnegative = Annotated[Finite, Field(ge=0)]
type PositiveInt = Annotated[StrictInt, Field(gt=0)]
type Index = Annotated[StrictInt, Field(ge=0)]


def nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("expected nonblank text")
    return value


type Nonblank = Annotated[str, StringConstraints(strict=True), AfterValidator(nonblank)]
EVENT_TYPE = "type"
EVENT_CODE = TypeAdapter(Annotated[StrictInt, Field(ge=0, le=8)])
SPAWN_AHEAD_TIME = "spawnAheadTime"
GEM_SPEED = "gemSpeed"
SONG_FILENAME = "songFilename"
SONG_END_TIME = "songEndTimeInSeconds"
TEMPO_SECTIONS = "tempoSections"
TEMPO_START = "startTimeInSeconds"
TEMPO_BPM = "beatsPerMinute"
HAS_GUIDE = "hasGuide"
BEAT_DIVISION = "beatDivision"
SUB_POSITIONS = "subPositions"


class InputError(ValueError):
    """The input cannot be interpreted under the checker's documented contract."""


class Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="allow")


def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in items:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def finite_tree(value: object) -> None:
    # JSON decoding also covers unknown fields, before model parsing.
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError("nonfinite JSON number")
    if isinstance(value, dict):
        for child in value.values():
            finite_tree(child)
    elif isinstance(value, list):
        for child in value:
            finite_tree(child)


class BeatInput(Model):
    beat: StrictInt
    numerator: Index
    denominator: PositiveInt

    @model_validator(mode="after")
    def proper_fraction(self) -> Self:
        if (
            self.numerator >= self.denominator
            or math.gcd(self.numerator, self.denominator) != 1
        ):
            raise ValueError(
                "require a reduced proper fraction with positive denominator"
            )
        return self

    @property
    def value(self) -> Fraction:
        return Fraction(self.beat) + Fraction(self.numerator, self.denominator)


class Position(Model):
    x: Finite
    y: Finite
    z: Finite

    def plus(self, other: Position) -> Position:
        return Position(x=self.x + other.x, y=self.y + other.y, z=self.z + other.z)

    def values(self) -> tuple[float, float, float]:
        return self.x, self.y, self.z


class EventInput(Model):
    type: StrictInt
    time: BeatInput
    position: Position
    has_guide: StrictBool = Field(alias=HAS_GUIDE)
    beat_division: PositiveInt = Field(alias=BEAT_DIVISION)
    sub_positions: tuple[Position, ...] = Field(alias=SUB_POSITIONS)


class BarrierInput(EventInput):
    type: Literal[0]


class GemInput(EventInput):
    type: Literal[1, 2]


class RibbonInput(EventInput):
    type: Literal[3, 4]
    sub_positions: Annotated[
        tuple[Position, ...], Field(alias=SUB_POSITIONS, min_length=2)
    ]

    @model_validator(mode="after")
    def zero_origin(self) -> Self:
        if self.sub_positions[0].values() != (0, 0, 0):
            raise ValueError("ribbon offsets must start at zero")
        return self


class OrientedInput(EventInput):
    type: Literal[5, 6, 7, 8]
    sub_positions: Annotated[
        tuple[Position, ...], Field(alias=SUB_POSITIONS, min_length=1)
    ]


def strict_event(value: object) -> object:
    if isinstance(value, dict):
        return {**value, EVENT_TYPE: EVENT_CODE.validate_python(value.get(EVENT_TYPE))}
    return value


type GameplayInput = Annotated[
    BarrierInput | GemInput | RibbonInput | OrientedInput,
    Field(discriminator=EVENT_TYPE),
    BeforeValidator(strict_event),
]


class TempoInput(Model):
    start: Nonnegative = Field(alias=TEMPO_START)
    bpm: Positive = Field(alias=TEMPO_BPM)


class MetadataInput(Model):
    filename: Nonblank = Field(alias=SONG_FILENAME)
    end: Positive = Field(alias=SONG_END_TIME)
    tempos: Annotated[tuple[TempoInput, ...], Field(alias=TEMPO_SECTIONS, min_length=1)]

    @model_validator(mode="after")
    def ordered_tempos(self) -> Self:
        if any(a.start >= b.start for a, b in pairwise(self.tempos)):
            raise ValueError("tempo section starts must increase strictly")
        return self


class HeaderInput(Model):
    name: Nonblank
    spawn_ahead_time: BeatInput | None = Field(default=None, alias=SPAWN_AHEAD_TIME)
    gem_speed: Positive | None = Field(default=None, alias=GEM_SPEED)

    @field_validator("spawn_ahead_time", "gem_speed", mode="before")
    @classmethod
    def supplied_value(cls, value: object) -> object:
        if value is None:
            raise ValueError("omit an absent header field rather than supplying null")
        return value

    @field_validator("spawn_ahead_time")
    @classmethod
    def positive_spawn(cls, value: BeatInput | None) -> BeatInput | None:
        if value is not None and value.value <= 0:
            raise ValueError(f"{SPAWN_AHEAD_TIME} must be positive")
        return value


class ChartDataInput(Model):
    events: tuple[GameplayInput, ...]


class ChartInput(Model):
    header: HeaderInput
    data: ChartDataInput


class ChoreographiesInput(Model):
    list: Annotated[tuple[ChartInput, ...], Field(min_length=1)]


class SongInput(Model):
    metadata: MetadataInput
    choreographies: ChoreographiesInput


class Knot(Model):
    beat: Fraction
    position: Position
    event: Index


class Event(Model):
    index: Index
    kind: Annotated[StrictInt, Field(ge=0, le=8)]
    beat: Fraction
    points: tuple[Knot, ...]

    @model_validator(mode="after")
    def path_matches_kind(self) -> Self:
        if (self.kind == 0) != (not self.points):
            raise ValueError("only barriers have no hand path")
        return self

    @property
    def hand(self) -> str | None:
        return None if self.kind == 0 else "left" if self.kind % 2 else "right"

    @property
    def end(self) -> Fraction:
        return self.points[-1].beat if self.points else self.beat

    @classmethod
    def from_input(cls, value: GameplayInput, index: int) -> Event:
        beat = value.time.value
        if isinstance(value, RibbonInput):
            points = tuple(
                Knot(
                    beat=beat + Fraction(i, value.beat_division),
                    position=value.position.plus(p),
                    event=index,
                )
                for i, p in enumerate(value.sub_positions)
            )
        else:
            points = (
                ()
                if isinstance(value, BarrierInput)
                else (Knot(beat=beat, position=value.position, event=index),)
            )
        return cls(index=index, kind=value.type, beat=beat, points=points)


class Chart(Model):
    index: Index
    name: Nonblank
    events: tuple[Event, ...]

    def lane(self, hand: str) -> list[Event]:
        return sorted(
            (e for e in self.events if e.hand == hand), key=lambda e: (e.beat, e.index)
        )


class Song(Model):
    filename: Nonblank
    end: Positive
    tempos: Annotated[tuple[tuple[Nonnegative, Positive], ...], Field(min_length=1)]
    charts: Annotated[tuple[Chart, ...], Field(min_length=1)]

    @classmethod
    def read(cls, path: Path) -> Song:
        def reject_constant(token: str) -> object:
            raise InputError(f"nonfinite JSON token: {token}")

        raw = json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=pairs,
            parse_constant=reject_constant,
        )
        finite_tree(raw)
        parsed = SongInput.model_validate(raw)
        return cls(
            filename=parsed.metadata.filename,
            end=parsed.metadata.end,
            tempos=tuple((t.start, t.bpm) for t in parsed.metadata.tempos),
            charts=tuple(
                Chart(
                    index=i,
                    name=c.header.name,
                    events=tuple(
                        Event.from_input(e, j) for j, e in enumerate(c.data.events)
                    ),
                )
                for i, c in enumerate(parsed.choreographies.list)
            ),
        )


class CheckOptions(Model):
    beat_zero: Finite | None
    audio_duration: Positive | None
    max_speed: Positive
    clearance: Positive
    max_x: Positive | None
    min_y: Finite | None
    max_y: Finite | None

    @model_validator(mode="after")
    def ordered_bounds(self) -> Self:
        if (
            self.min_y is not None
            and self.max_y is not None
            and self.min_y > self.max_y
        ):
            raise ValueError("--min-y cannot exceed --max-y")
        return self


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
        options = CheckOptions(
            beat_zero=beat_zero,
            audio_duration=audio_duration,
            max_speed=max_speed,
            clearance=clearance,
            max_x=max_x,
            min_y=min_y,
            max_y=max_y,
        )
        song = Song.read(file)
        needs_clock = selected != [Check.structure]
        if needs_clock and options.beat_zero is None:
            raise InputError(
                "supply --beat-zero SECONDS after confirming the timing origin; it is not inferred from metadata"
            )
        if needs_clock and (len(song.tempos) != 1 or song.tempos[0][0] != 0):
            raise InputError(
                "timed checks support one constant-tempo section starting at 0 only; tempo changes need verified piecewise conversion"
            )
        zero = options.beat_zero if options.beat_zero is not None else 0.0
        spb = 60 / song.tempos[0][1]
        end = (
            min(song.end, options.audio_duration)
            if options.audio_duration is not None
            else song.end
        )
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
                        chart,
                        spb,
                        options.max_speed,
                        options.max_x,
                        options.min_y,
                        options.max_y,
                    )
                    metrics = {"maximum_linear_speed": peak}
                else:
                    issues, minimum = collision_issues(
                        chart, options.clearance, spb, zero
                    )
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
        ValidationError,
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
