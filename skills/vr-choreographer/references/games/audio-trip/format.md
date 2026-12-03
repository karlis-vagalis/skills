# Audio Trip ATS format notes

## Evidence and scope

These notes summarize the community-maintained
[ats-types source](https://github.com/hn3000/ats-types/blob/f1d01da202df745153a83a4265ed69658cb2bc59/src/ats.ts),
not an official current schema. Its latest inspected commit is from 2023.
Use it alongside current files, documentation, and installed game event
examples, not as proof that a newly constructed document is complete or accepted.
The agent authors metadata and movements; a user-created export is not required.

## Inspect the boundary first

An ATS document is JSON-like, with these observed containers:

| Location | Role |
| --- | --- |
| `metadata` | Audio reference, song information, tempo, scene, and song-level events |
| `metadata.songFilename` | Referenced external audio filename |
| `metadata.tempoSections[]` | Section start in seconds, BPM, meter, and new-measure flag |
| `choreographies.list[]` | One or more difficulty/variant entries |
| `choreographies.list[].header` | Variant identity, name, spawn-ahead time, speed, and other settings |
| `choreographies.list[].data.events[]` | Gameplay objects |

Inspect an actual file's paths before querying or mutating it. Preserve unknown
fields and author metadata. Do not fabricate account IDs or repurpose built-in
song IDs. Let the editor establish identity/hash behaviour for the current version.

Older files may contain bare `NaN`, which strict JSON rejects. Diagnose the
exact location; distinguish a numeric token from the text inside a string.
Avoid global text replacements. If tooling cannot parse it without changing
meaning, request an editor re-export or explicit handling of that field.
Generate finite JSON numbers for new numeric gameplay values.

## Gameplay timing

Event `time` uses a mixed-number beat representation:

```json
{"beat": 12, "numerator": 1, "denominator": 2}
```

This represents beat 12½, **not** 12.5 seconds. Use integer components, a positive
denominator, and a reduced proper fraction. Confirm the whole-beat convention
and timing origin against the export and editor before placing events.

For a confirmed constant-tempo section, relative time conversion is
`deltaSeconds = deltaBeats * 60 / BPM`. Tempo changes require piecewise
conversion and verified section alignment. Do not blindly add
`firstBeatTimeInSeconds`, tempo-section starts, or `leadingSilenceSeconds`:
their interaction must be checked by round-trip playback. The official guide
distinguishes the first whole beat from the playable song start.

Song-level `songEventTracks` instead use `startTimeInSeconds` and
`endTimeInSeconds`. Do not mix their time units with gameplay beat times.

## Observed gameplay event types

| Code | Object |
| --- | --- |
| 0 | Barrier |
| 1 / 2 | Left / right gem |
| 3 / 4 | Left / right ribbon |
| 5 / 6 | Left / right drum |
| 7 / 8 | Left / right directional gem |

Other observed event fields are `hasGuide`, `beatDivision`, `position`,
`subPositions`, and `broadcastEventID`. Installed examples may also contain
`fx1Index` and `fx2Index`; preserve the matching type's FX and orientation fields
rather than assuming every type shares gem defaults. Establish field structure
from current files, documentation, or installed game examples rather than
guessing defaults or requiring the user to record examples.

Read-only inspection of installed Unity TextAsset data can provide serialized
choreography headers and event examples even when Songs is empty. In inspected
build 18693415, such JSON was present in `AudioTrip_Data/sharedassets0.assets`.
Treat that as a discovery hint, not a stable offset or universal file location.
Use field shapes to author original movement; do not redistribute built-in maps,
music, or extracted game assets.

- Positions are described in meters for a reference dancer of roughly 1.55 m;
  X is left/right, Y is floor-relative height, Z is usually zero. This is not
  proof of the current player's calibrated reach.
- Ribbon `subPositions` are offsets relative to the head; the first is zero.
  Control-point timing depends on `beatDivision`. The source recommends
  divisions of 1 or 2 for smooth ribbons.
- Drum/directional-gem subpositions encode orientation, not a ribbon path.
- Barrier coordinates have special offset/rotation semantics. Do not interpret
  them like gem positions; establish their shape and behaviour from current
  examples before authoring them.
- `hasGuide` concerns trails between regular gems of the same hand.
- `broadcastEventID` can link successful actions to environment effects.

Headers include `spawnAheadTime` (beat representation) and `gemSpeed`
(described in m/s). Neither is simply a notes-per-second difficulty setting.
Community `choreoType` values are 0 Generic, 1 Beginner, 2 Regular, 3 Expert,
and 4 Cardio; verify against the export.

## Validation checklist

Use the bundled [checker CLIs](checkers.md) for the documented observed subset.
They are read-only and report unsupported timing rather than guessing it.

1. Parse the actual input; reject unexpected structures rather than dropping fields.
2. Check referenced audio exists and resolves within the intended package.
3. Require finite positions, positive tempo, valid beat fractions, and recognized
   event shapes for the types being changed.
4. Resolve times against confirmed timing semantics, including ribbon endpoints.
5. Check per-hand overlaps, spatial jumps, guide continuity, and recovery time.
6. Preserve unrelated choreographies and song-level/environment tracks.
7. Reopen in the game and playtest. Passing these checks is not game validation.

Avoid adding environment tracks in a first map. Their scene-specific payloads
and sometimes JSON-encoded strings introduce a separate compatibility surface.
