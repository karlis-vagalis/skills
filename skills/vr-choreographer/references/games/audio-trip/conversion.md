# Convert an existing Synth Riders map

Use [TripSitter](https://github.com/Blogshot/trip-sitter) as an optional route when
the user already has a Synth Riders `.synth` map they may use. It converts
existing choreography; it does not turn raw audio into dance movements.

## Scope and limitations

- The documented supported direction is **Synth Riders → Audio Trip**.
  The reverse direction is explicitly not supported in its README.
- Source code creates ATS metadata and gameplay events, including gems,
  ribbons, and barriers, and references the packaged Ogg audio.
- The README warns of inaccurate timing, difficult reaches, omitted center
  barriers, and differing diagonal barrier angles. Converted maps need rework.
- The latest published installer inspected was **v0.2.5, 2021-08-14**.
  Later repository maintenance does not establish current format compatibility.
- The inspected timing code rounds milliseconds per beat and uses fixed
  coordinate scaling. Check drift, alignment, and reach across the full song;
  do not treat these transforms as a current normative ATS specification.
- The application includes deployment behaviour that copies into game
  directories and attempts connected Quest transfer. Do not assume conversion
  is output-only; review the destination and request approval before running it.

## Workflow

1. Confirm the source map, its audio, attribution, and permission to convert.
   An available download does not establish redistribution permission.
2. Obtain the tool from its repository/release page. Explain the old installer
   and verify the user's platform; do not bypass unsigned-app warnings or
   install dependencies without approval.
3. Work with copies and preserve the original package. Confirm deployment
   destinations and backups before allowing the application to write.
4. Follow its documented drag-and-drop `.synth` workflow. Inspect the resulting
   ATS and referenced audio against a current editor export.
5. Review timing, per-hand transitions, ribbons, and all barriers. Begin with
   a short passage and reopen in Choreographer before a full playtest.
6. Use the user's headset deployment reference for the confirmed game host.
   The converter's deployment assumptions are not proof of device support.

Prefer direct audio analysis plus a current Audio Trip export for new songs.
Do not generate an intermediate Synth Riders map merely to avoid ATS authoring.

## License and sources

TripSitter is GPL-3.0. Keep it an independently installed optional tool; do not
copy its implementation into this MIT repository without a license review.

Sources checked 2026-12-03:
[README](https://github.com/Blogshot/trip-sitter#readme),
[release](https://github.com/Blogshot/trip-sitter/releases/tag/v0.2.5),
[conversion source](https://github.com/Blogshot/trip-sitter/tree/a3eadf6/SR_to_AT).
Conversion and game playback have not been tested for this skill.
