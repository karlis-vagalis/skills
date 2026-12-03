#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pydantic>=2.14.4",
#     "typer",
# ]
# ///
"""Read-only ATS audio-reference, container/codec and playable-end checks."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Annotated

import typer
from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictStr,
)

SONG_FILENAME = "songFilename"
SONG_END_TIME = "songEndTimeInSeconds"
PROBE_FORMAT = "format"
PROBE_CONTAINER = "format_name"
PROBE_CODEC_TYPE = "codec_type"
PROBE_CODEC_NAME = "codec_name"

type Finite = Annotated[float, Field(strict=True, allow_inf_nan=False)]
type Positive = Annotated[Finite, Field(gt=0)]
type Nonnegative = Annotated[Finite, Field(ge=0)]


def nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("expected nonblank text")
    return value


type Nonblank = Annotated[StrictStr, AfterValidator(nonblank)]


class Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="allow")


class AudioReference(Model):
    filename: Nonblank = Field(alias=SONG_FILENAME)
    end: Positive = Field(alias=SONG_END_TIME)


class AudioDocument(Model):
    metadata: AudioReference

    @classmethod
    def read(cls, path: Path) -> AudioDocument:
        def reject(token: str) -> object:
            raise ValueError(f"nonfinite JSON token: {token}")

        def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError(f"duplicate JSON key: {key}")
                result[key] = value
            return result

        raw = json.loads(
            path.read_text(encoding="utf-8-sig"),
            parse_constant=reject,
            object_pairs_hook=pairs,
        )
        return cls.model_validate(raw)


def probe_seconds(value: object) -> object:
    # FFprobe serializes duration as text; convert only that documented form.
    return float(value) if isinstance(value, str) else value


class ProbeFormat(Model):
    duration: Annotated[Positive, BeforeValidator(probe_seconds)]
    container: Nonblank = Field(alias=PROBE_CONTAINER)


class ProbeStream(Model):
    kind: Nonblank = Field(alias=PROBE_CODEC_TYPE)
    codec: StrictStr | None = Field(default=None, alias=PROBE_CODEC_NAME)


class Probe(Model):
    format_info: ProbeFormat = Field(alias=PROBE_FORMAT)
    streams: tuple[ProbeStream, ...]


class ProbeOptions(Model):
    tolerance: Nonnegative


def main(
    file: Annotated[
        Path,
        typer.Argument(
            exists=True, dir_okay=False, readable=True, help="ATS file; never modified."
        ),
    ],
    audio_root: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            file_okay=False,
            help="Audio package directory; defaults to the ATS file's directory.",
        ),
    ] = None,
    tolerance: Annotated[
        float,
        typer.Option(
            help="Allowed metadata-end rounding beyond measured container duration, in seconds."
        ),
    ] = 0.05,
    json_output: Annotated[
        bool, typer.Option("--json", help="Emit one JSON report on stdout.")
    ] = False,
) -> None:
    """Check referenced audio using local FFprobe; no conversion, transfer or network.

    This checks the observed metadata subset and supported Ogg Vorbis / PCM WAV
    packaging. Container probing is not full decoding or an Audio Trip import test.
    Exit: 0 no findings, 1 findings, 2 invalid input or unavailable/failed FFprobe.
    """
    try:
        options = ProbeOptions(tolerance=tolerance)
        reference = AudioDocument.read(file).metadata
        root = (audio_root or file.parent).resolve()
        audio = (root / reference.filename).resolve()
        issues = []
        measured = None
        container = None
        codecs = []
        if not audio.is_relative_to(root):
            issues.append("audio reference resolves outside the package directory")
        elif not audio.is_file():
            issues.append("referenced audio file is missing")
        else:
            executable = shutil.which("ffprobe")
            if executable is None:
                raise ValueError(
                    "ffprobe is required; install FFmpeg separately, then rerun"
                )
            result = subprocess.run(
                [
                    executable,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration,format_name:stream=codec_type,codec_name",
                    "-of",
                    "json",
                    str(audio),
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            if result.returncode:
                raise ValueError(f"ffprobe failed: {result.stderr.strip()[:500]}")
            probe = Probe.model_validate_json(result.stdout)
            measured = probe.format_info.duration
            container = probe.format_info.container
            codecs = [s.codec for s in probe.streams if s.kind == "audio"]
            if not codecs:
                issues.append("no audio stream found")
            elif len(codecs) != 1 or len(probe.streams) != 1:
                issues.append(
                    "expected one audio stream without additional streams; inspect packaging"
                )
            if container == "ogg":
                if audio.suffix.lower() != ".ogg" or codecs != ["vorbis"]:
                    issues.append(
                        "Ogg packaging must use a .ogg filename and Vorbis, not Opus"
                    )
            elif container == "wav":
                if audio.suffix.lower() != ".wav" or not all(
                    c is not None and c.startswith("pcm_") for c in codecs
                ):
                    issues.append(
                        "this check supports .wav PCM packaging; other WAV codecs require separate game verification"
                    )
            else:
                issues.append(
                    "unsupported container for this check; expected Ogg Vorbis or PCM WAV"
                )
            if reference.end > measured + options.tolerance:
                issues.append(
                    f"ATS playable end {reference.end:.6f}s exceeds measured duration {measured:.6f}s"
                )
        report = {
            "file": str(file),
            "audio": str(audio),
            "ok": not issues,
            "issues": issues,
            "container": container,
            "codecs": codecs,
            "duration": measured,
            "limitations": [
                "Container duration is not a full decoded-sample measurement.",
                "This does not verify beat alignment, game import or playback.",
            ],
        }
        if json_output:
            typer.echo(json.dumps(report, allow_nan=False))
        else:
            typer.echo(f"{'FAIL' if issues else 'PASS'} audio: {audio}")
            for issue in issues:
                typer.echo(f"  {issue}")
        raise typer.Exit(1 if issues else 0)
    except (
        ValueError,
        TypeError,
        OSError,
        UnicodeError,
        ArithmeticError,
        RecursionError,
        subprocess.TimeoutExpired,
    ) as error:
        typer.echo(f"error: {error}", err=True)
        raise typer.Exit(2) from error


if __name__ == "__main__":
    typer.run(main)
