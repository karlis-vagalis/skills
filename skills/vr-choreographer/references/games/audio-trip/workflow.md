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
- **New choreography from audio:** follow the export-first workflow below. Use
  [local audio analysis](../../audio-analysis.md) with librosa to establish timing;
  the agent still designs movement and the game validates the resulting file.

## First song: establish a working scaffold

1. Obtain the user's local audio. If conversion is necessary, export Ogg
   **Vorbis**, not merely any codec in an Ogg container. Suggest FFmpeg or
   Audacity as conversion options; see [Audio conversion](#audio-conversion).
2. Confirm the game's actual Songs directory and copy the new audio there
   only with approval. Keep the original unchanged.
3. In the game, select **Custom**, find the audio under **New Songs**, and
   configure title, artist, BPM, first whole-beat alignment, and playable start/end.
   Use the metronome to check alignment across the song.
4. Save, then use Choreographer to create a short custom choreography.
   Include examples of intended objects, especially ribbons or barriers.
5. Obtain the resulting `.ats` from Songs. Make a separate working copy.
   Inspect its real fields before writing transformations.
6. Read [ATS format notes](format.md). Extend the export with a
   short draft, retain metadata not understood, and import that draft for a
   round-trip check before expanding it.

This export-first route lets the game supply version-specific defaults, IDs,
and timing conventions instead of relying on a speculative hand-written schema.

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
- Use a separate local output directory. Do not overwrite another song or
  silently modify the user's only export.
- Check every choreography's event times and endpoints against the playable
  interval and the actual decoded audio duration.
- Check both the song's appearance in Custom and its opening in Choreographer.
  Play a short passage and compare alignment near the start, middle, and end.
- Report syntax checks, game import, and headset playtesting separately.

The skill documents optional analysis and conversion tools but bundles no
analyzer, generator, or complete ATS validator. Explain missing capabilities
rather than fabricating an analyzed map.
