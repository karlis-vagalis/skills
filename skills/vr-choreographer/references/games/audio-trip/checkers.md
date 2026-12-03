# Read-only ATS checker CLIs

Bundled scripts accept an ATS file, report findings and never rewrite the map or
audio. They contain no deployment commands, host configuration or credentials.
Use `uv` with Python 3.13; PEP 723 metadata declares dependencies. FFprobe is
needed only for audio probing. Initial dependency resolution may require network
access; the checkers themselves do not upload, download or install anything.

Examples assume the current directory is this skill's directory. Otherwise use
absolute paths to the scripts and input files; neither script depends on the
caller's working directory. `--help` describes options.

## Structure, timing, transitions and collision candidates

```sh
uv run --python 3.13 --script scripts/check-ats.py /path/to/song.ats --check structure
uv run --python 3.13 --script scripts/check-ats.py /path/to/song.ats --beat-zero 0 --json
```

The second command runs all four checks. **Replace `0` with the confirmed audio
seconds corresponding to beat zero.** Do not blindly add first-beat, leading
silence and tempo-start fields; see [ATS timing](format.md#gameplay-timing).

| Check | Coverage |
| --- | --- |
| `structure` | Strict finite JSON without duplicate keys; observed metadata/event containers, known types 0–8, finite vectors, canonical rational beat fractions, positive divisions, ribbon offset origin and orientation presence |
| `timing` | All variants' heads and ribbon endpoints against the audio interval; nonpositive same-hand recovery intervals and overlaps |
| `transitions` | Linear speeds between successive hand control points, including ribbon internals and transitions; optional reference-coordinate reach bounds |
| `collisions` | Continuous closest approach of overlapping piecewise-linear left/right hand segments, including inferred inter-target travel; detects collisions between sample times |

Select checks by repeating `--check`:

```sh
uv run --python 3.13 --script scripts/check-ats.py /path/to/song.ats \
  --check timing --check collisions --beat-zero 0 --audio-duration 180.0 --json
```

Replace the duration with an actual measurement; report whether it is decoded
sample duration or a container estimate. Without it, bounds use metadata only.
`--audio-root /path/to/package` additionally checks that the referenced audio
exists inside that directory during the structure check.

`--max-speed` defaults to 3 reference metres/second; `--clearance` defaults to
0.18 reference metres. These are adjustable **review heuristics**, not validated
human limits or game constants. Do not equate ATS `handRadius` with the physical
controller radius. Optional `--max-x`, `--min-y` and `--max-y` apply caller-supplied
reference-coordinate bounds, not universal player reach. Flag findings for review;
do not automatically clip positions, erase crossings or rewrite rhythms.

Timed checks currently support **one constant-tempo section starting at zero**
and require an explicitly confirmed `--beat-zero`. Multiple tempo sections are
structurally inspected but rejected for timed analysis, not incorrectly flattened
to an average BPM. Verify their piecewise timing separately. Timing findings
prevent dependent trajectory checks from being reported as passes.

The collision model is exact for its linear segments, not the game's actual
ribbon spline or the player's motion. Intentional midline crossing is allowed;
height-separated crossings need not be collision candidates. Barriers and
orientation vectors are not treated as ordinary hand paths. Head/barrier,
arm/body and free-hand clearance, occlusion, balance, calibration, musical fit
and actual physical comfort remain unverified. Sparse paths or a missing hand
provide less evidence, not proof of safety.

## Audio reference and packaging

```sh
uv run --python 3.13 --script scripts/check-ats-audio.py /path/to/song.ats --json
uv run --python 3.13 --script scripts/check-ats-audio.py /path/to/song.ats \
  --audio-root /path/to/package --json
```

The default audio root is the ATS file's directory. Resolving a reference outside
the package, including through a symlink, is a finding; no outside file is probed.
The script invokes local FFprobe without a shell and checks:

- Referenced audio exists within the package.
- Actual container, extension and codec agree with Ogg **Vorbis** or PCM WAV.
  Renaming another codec to `.ogg` does not pass. Other WAV codecs need separate
  game verification; additional streams are flagged for packaging review.
- Metadata playable end does not exceed probed duration plus an explicit rounding
  tolerance (`--tolerance`, default 0.05 seconds).

FFprobe reports container information, not a full decode, beat-alignment test or
proof that Audio Trip plays the file. No conversion is performed.

## Output, exits and tests

Both scripts print readable findings by default, or one complete JSON report on
stdout with `--json`. Input/tool errors go to stderr. Exit status is **0** for no
findings, **1** for findings/skipped dependent checks, and **2** for invalid input,
options, unavailable tools or unsupported timing. A pass refers only to the
requested checks and documented subset, not the complete official game schema.

Run the black-box CLI tests from this skill's directory:

```sh
uv run --python 3.13 --script scripts/check-ats.py --help
uv run --python 3.13 --script scripts/check-ats-audio.py --help
uv run --python 3.13 --script tests/test-checkers.py
```

The first two invocations prepare script environments; test subprocesses use
`uv --offline`. Tests use synthetic ATS/PCM data in temporary directories, check
exit/output behaviour and input-byte preservation, and include generated
beat-grid/translation invariants. Real audio probing requires local FFprobe.
No personal maps, recordings or device access are needed.
