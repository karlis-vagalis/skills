#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "typer",
# ]
# ///
"""Read-only ATS audio-reference, container/codec and playable-end checks."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

import typer


@dataclass(frozen=True)
class AudioReference:
    filename: str
    end: float

    @classmethod
    def read(cls, path: Path) -> AudioReference:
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
        if not isinstance(raw, dict) or not isinstance(raw.get("metadata"), dict):
            raise TypeError("expected an ATS metadata object")
        filename = raw["metadata"].get("songFilename")
        end = raw["metadata"].get("songEndTimeInSeconds")
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("metadata.songFilename: expected nonempty text")
        if type(end) not in (int, float) or not math.isfinite(end) or end <= 0:
            raise ValueError(
                "metadata.songEndTimeInSeconds: expected a finite positive number"
            )
        return cls(filename, float(end))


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
        if not math.isfinite(tolerance) or tolerance < 0:
            raise ValueError("--tolerance must be finite and nonnegative")
        reference = AudioReference.read(file)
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
            probe = json.loads(result.stdout)
            if (
                not isinstance(probe, dict)
                or not isinstance(probe.get("format"), dict)
                or not isinstance(probe.get("streams"), list)
            ):
                raise ValueError(
                    "ffprobe did not return expected format/stream information"
                )
            measured = float(probe["format"].get("duration", "nan"))
            if not math.isfinite(measured) or measured <= 0:
                raise ValueError("ffprobe did not report a finite positive duration")
            container = probe["format"].get("format_name")
            streams = probe["streams"]
            if not all(isinstance(s, dict) for s in streams):
                raise ValueError("ffprobe returned an unexpected stream record")
            codecs = [
                s.get("codec_name") for s in streams if s.get("codec_type") == "audio"
            ]
            if not codecs:
                issues.append("no audio stream found")
            elif len(codecs) != 1 or len(streams) != 1:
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
                    isinstance(c, str) and c.startswith("pcm_") for c in codecs
                ):
                    issues.append(
                        "this check supports .wav PCM packaging; other WAV codecs require separate game verification"
                    )
            else:
                issues.append(
                    "unsupported container for this check; expected Ogg Vorbis or PCM WAV"
                )
            if reference.end > measured + tolerance:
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
