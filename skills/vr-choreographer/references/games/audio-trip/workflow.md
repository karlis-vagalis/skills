# Audio Trip workflow

Read [Research](research.md) for sources and evidence boundaries. These
instructions cover custom music, not extraction or redistribution of built-in songs.

## What the game supports

The official Steam listing advertises custom songs and an in-VR
**Choreographer** editor. Gameplay includes gems, ribbons, drums, and barriers.
The official custom-song guide documents:

- Ogg Vorbis (`.ogg`) audio, recommended for smaller files.
- WAV audio as another supported input. Do not assume direct MP3 support:
  the guide describes that as future work, not a released capability.
- `.ats` files for saved custom song/choreography data.
- A **Custom → New Songs** workflow with title/artist, automatic or manual
  BPM setup, start/end controls, and a beat metronome.

UI labels and storage access may change. Confirm the installed version.

## Choose a starting point

- **Existing song choreography:** check the [community libraries](community-library.md)
  for a matching recording and suitable difficulty before mapping from scratch.
- **Existing Synth Riders map:** consider [TripSitter conversion](conversion.md),
  then review the result as a draft rather than assuming equivalent gameplay.
- **Human skeletal dance material:** use the [MoCap workflow](../../motion-capture.md)
  to select and retarget permitted phrases. This is movement material for an
  authored score, not a direct skeleton-to-ATS file conversion.
- **New choreography from audio:** author the metadata and movements yourself using
  the workflow below. Use
  [local audio analysis](../../audio-analysis.md) with librosa to establish timing;
  the agent still designs movement and the game validates the resulting file.

## Author song metadata and choreography

1. Obtain the audio and convert if necessary to Ogg **Vorbis**, not merely any
   codec in an Ogg container; see [Audio conversion](#audio-conversion).
2. Read [Song metadata and lyrics](../../song-metadata.md). Identify title and
   artist, measure duration, analyze BPM and beat phase, and seek synchronized
   lyrics where available. Fill these fields yourself, not through user setup.
3. Confirm the game version and inspect existing ATS files and their field paths.
   Reuse a current file as a scaffold when available. If absent or empty, consult
   current documentation and installed game's serialized event examples; an empty
   export does not require the user to record gems or ribbons for you.
4. Read [ATS format notes](format.md). Establish supported metadata defaults,
   event shapes, and time semantics from evidence. Preserve unknown fields and
   existing identities; use only verified game-supported handling for new IDs.
   Copy field shapes, not built-in choreography sequences or music.
5. Populate title, artist, audio filename, measured duration/playable bounds,
   tempo sections, preview settings, and relevant difficulty header fields using
   the established schema. Do not copy erroneous automatic tempo resets or
   another song's timing; verify changes against the actual audio.
6. Apply [Choreography](../../choreography.md) and the existing
   [human-map findings](human-map-findings.md); no fresh comprehensive study is
   needed per song. Score body-led phrases before assigning objects: musical
   foreground, weight/level changes, coordinated side or cross-body paths,
   dynamics, preparation and recovery. Use full ribbon paths and meaningful
   motif returns, not object counts or independent hand lanes as a proxy for
   dance. Pilot a representative passage before expanding the full song.
7. Deliver the completed ATS and audio to the confirmed Songs directory with
   approval. The user's role is to try the choreography and report feedback,
   not to fill in metadata or create seed movements.

The official guide's Custom → New Songs setup is a manual alternative, not a
prerequisite to agent authoring. Game import and human playtesting remain
necessary checks; do not claim them completed from a valid JSON file alone.

## Audio conversion

Suggest FFmpeg for command-line conversion from MP3, FLAC, M4A, WAV, or other
formats it can decode. Audacity's Ogg Vorbis export is a graphical alternative
and is documented by the official guide. Check tool availability first; do not
install software without approval.

For example, with an FFmpeg build that includes the `libvorbis` encoder:

```sh
ffmpeg -n -i "input.mp3" -map 0:a:0 -vn -c:a libvorbis -q:a 5 "output.ogg"
```

Replace the input filename with the user's actual file. This selects the first
audio stream, omits video/cover art, and explicitly encodes Vorbis rather than
relying on the `.ogg` extension. `-n` refuses to overwrite an existing output;
choose a new filename if necessary. Preserve the source and prefer a lossless
source when available to avoid additional lossy transcoding.

If FFprobe is available, check the resulting codec and duration:

```sh
ffprobe -v error -select_streams a:0 -show_entries stream=codec_name:format=duration -of default=noprint_wrappers=1 "output.ogg"
```

Expect `codec_name=vorbis`. Establish beat timing against this final audio file,
not a different source encoding. Encoding success does not replace checking
that Audio Trip loads and plays the file.

## Locate the Songs directory

**Windows PCVR** (official guide):

```text
%USERPROFILE%\AppData\LocalLow\Kinemotik Studios\Audio Trip\Songs
```

**Quest standalone** (official guide; file-transfer view):

```text
Android/data/com.KinemotikStudios.AudioTripQuest/files/Songs
```

**Pico standalone** (older community sync documentation, not independently
verified on a current device):

```text
Android/data/com.KinemotikStudios.AudioTrip/files/Songs
```

**Steam application ID:** `826540`.

For host selection, Proton path resolution, transfer, and device-specific checks,
load the matching headset/runtime reference from the skill entry point. Resolve
these game-specific paths on the confirmed game host, not necessarily the headset.

## Package and verify

- Deliver the `.ats` and its referenced audio together; follow the export's
  filename/path conventions, including case sensitivity.
- Prepare files in the temporary workspace. For revisions, replace the selected
  choreography in the same ATS with a stable name, not a new numbered song or
  variant. Back up the current file outside Songs before replacement; preserve
  unrelated user-authored variants. Remove only identified superseded drafts
  when consolidating entries, not arbitrary content.
- Run the [read-only checker CLIs](checkers.md) with confirmed timing origin.
  Check every choreography's event times and endpoints against the playable
  interval and actual audio duration, including complete ribbons. Treat linear
  path findings as review candidates, not a physical-safety certificate.
- Check both the song's appearance in Custom and its opening in Choreographer.
  Play a short passage and compare alignment near the start, middle, and end.
- Report syntax checks, game import, and headset playtesting separately.

The skill bundles read-only checkers for an observed ATS subset, not a complete
official validator, audio analyzer, generator or deployment script. Explain
unsupported timing and missing capabilities rather than fabricating an analysis
or treating a technical pass as game/playtest verification.
