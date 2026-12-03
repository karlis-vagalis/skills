# Research and sources

Checked: 2026-12-03. Recheck against the installed game before relying on
version-sensitive behaviour.

## Primary sources

1. [Audio Trip on Steam](https://store.steampowered.com/app/826540/Audio_Trip/)
   — confirms custom songs/choreographies, the in-VR Choreographer, gameplay
   mechanics, and SteamVR support. It does not establish Steam Frame-specific
   compatibility or native Linux support.
2. [Kinemotik Studios: Audio Trip](https://www.kinemotik.com/audiotrip/)
   — developer site linking the official custom choreography guide.
3. [Custom songs and choreography](https://docs.google.com/document/u/2/d/e/2PACX-1vRNXVvIS_F7GpYShLlePkGJqUekDe3UJF5dSE-7ozvj8DoeusP-3DkqgklGnmHqFKlMr9tVNuMVyUry/pub)
   — official guide linked by the developer. Documents PCVR and Quest Songs
   paths, ATS files, Ogg Vorbis/WAV audio, and automatic/manual BPM configuration.
   No clear version/date is shown; UI and storage details may be older.

## Community technical evidence

4. [hn3000/ats-types](https://github.com/hn3000/ats-types)
   — TypeScript descriptions based on documentation, Discord discussions,
   and saved-file inspection.
   [Inspected source revision](https://github.com/hn3000/ats-types/blob/f1d01da202df745153a83a4265ed69658cb2bc59/src/ats.ts)
   (2023-10-20) describes metadata, beat fractions, event types, coordinates,
   ribbons, and headers. Its README notes nonstandard NaN values in some files.
   This is community evidence, not a normative schema.
5. [ATchoreography/atcd_choreo_sync](https://github.com/ATchoreography/atcd_choreo_sync)
   — older community installation paths for Windows, Quest, and Pico.
   The repository is archived. Use its paths as discovery hints; do not make
   this sync application a dependency.
6. [Song-event-track notes](https://github.com/hn3000/ats-types/blob/f1d01da202df745153a83a4265ed69658cb2bc59/docs/song-event-tracks.md)
   — scene/environment payload notes. These are separate from gameplay movement
   events and are not needed for a first map.

## Analysis, conversion, and community maps

- [Local audio analysis](../../audio-analysis.md) links librosa's primary API
  documentation and explains synth_auto_map's limited timing-assistance role.
- [TripSitter conversion](conversion.md) records supported direction, release
  age, conversion caveats, deployment side effects, and license boundaries.
- [Community libraries](community-library.md) documents TrippyTunes and ATCD Songs,
  with catalog/reuse caveats and source-check dates.
- [Human-map findings](human-map-findings.md) captures the inspected audio/map
  sample, coordinated movement patterns and diagnostic pitfalls. Apply this
  existing evidence when authoring rather than repeating the study per song.
- [Choreography](../../choreography.md) integrates dance-education, developer,
  mapping and groove research into a body-led movement-score workflow.
- [Beat Saber tool candidates](../beat-saber/tools.md) are separate research
  references, not Audio Trip exporters or verified game support.

## Current boundaries

- Current editor metadata and installed serialized event examples were inspected
  in build 18693415. See [format notes](format.md) for what those establish;
  no complete official ATS schema is claimed.
- On-device Proton execution, SSH deployment, and user playback were observed on
  one Steam Frame setup. See its deployment reference through the skill entry
  point; do not generalize that to all versions or runtimes.
- Beat/onset analysis, synchronized lyric retrieval, and valid event structure
  do not establish musical quality. Dense spectral peaks are not isolated
  vocals or verified word-level alignment. Generated movement still needs
  representative musical and physical playtesting.
- YouTube subtitle retrieval may succeed as a command while producing no
  requested-language captions. Matching community LRC is an optional fallback,
  not proof that every line or word matches the recording.
- Search discovery was limited: Google and DuckDuckGo returned challenges;
  Bing returned irrelevant results. Primary pages and community source code
  above were read directly. No Reddit/Hacker News claims are used.
- The older atcd.club community domain failed DNS resolution during research.
  It is not a required installation or distribution service.
