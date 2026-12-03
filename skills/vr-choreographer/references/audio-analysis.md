# Local audio analysis

Use this reference to establish timing before choosing movement. This layer is
game-independent: FFmpeg prepares audio, librosa analyzes it, and the game
reference defines how the results become gameplay events.

## Tool choice

- **FFmpeg / FFprobe:** conversion, codec inspection, and decoded-file checks.
  Use the target game's required encoding; an extension alone does not establish
  codec compatibility.
- **[librosa](https://librosa.org/doc/latest/index.html):** local Python music
  analysis. Recommend it for tempo, beat positions, onset candidates, and
  features that help identify changes in musical energy.
- **Game editor:** use its metronome and timeline to confirm alignment and
  correct estimates. Analysis is optional when the editor already provides
  a sufficient verified timing grid.

Check available tools and versions before proposing commands. Ask before adding
dependencies, use an isolated environment in a unique session subdirectory under
`/tmp/` unless the user chooses another location, and install with the chosen
package manager rather than silently changing the user's Python installation.
Keep downloaded audio and analysis outputs in that same temporary workspace.

## Analysis workflow

1. Analyze the final audio file that the game will play. Record its duration,
   original sample rate, and any resampling or channel mixing used for analysis.
   Do not silently replace the playable file with librosa's analysis waveform.
2. Load with an explicit sampling policy. librosa may resample and mix channels
   depending on load options; carry the returned sample rate through every
   subsequent calculation.
3. Estimate pulse and beat positions using
   [beat tracking](https://librosa.org/doc/latest/api/beat.html).
   `librosa.beat.beat_track` estimates tempo and beat locations;
   `librosa.beat.plp` estimates predominant local pulse. Compare half/double-tempo
   interpretations with the audible rhythm.
4. Use [onset detection](https://librosa.org/doc/latest/api/onset.html) for
   candidate accents: `onset_strength` measures spectral change and
   `onset_detect` picks onset candidates. These are not automatically dance
   targets, downbeats, or phrase boundaries.
5. Inspect local tempo and energy changes. Harmonic/percussive separation can
   help isolate rhythmic material, but is optional and may introduce artifacts.
   Do not force a constant BPM onto a drifting recording.
6. Convert frame indices to seconds using the same sample rate and hop length,
   or request time units where supported. Preserve unquantized timestamps;
   choose the intended musical subdivisions after verifying metre and phrase
   rhythm, then encode them using the target game's timing rules. Do not preserve
   every detector's micro-offset as if it were expressive syncopation.
7. Compare candidate timing with the editor metronome near the beginning,
   middle, and end. Distinguish a fixed offset from accumulating drift.
8. Combine audio evidence with the lyric/recording checks in
   [Song metadata and lyrics](song-metadata.md). Compare actual vocal entries,
   accented syllable groups, phrase endings, and instrumental gaps with any
   synchronized transcript. Frequency bands or harmonic/percussive separation
   are analysis cues, not proven isolated vocal/instrument stems.
9. Build a timestamped musical cue map before authoring: distinguish percussion
   hits, sustained material, vocal call/response, transitions and silence. Pass
   these cues to movement design, not just a single BPM and loudness curve.
   Feed that evidence into the body-led movement score in
   [Choreography](choreography.md). Do not use bands as instrument labels or a
   nearby peak as proof of a chosen syllabic accent. Reuse the established
   choreography baseline rather than repeating broad research.

## Report useful evidence

Keep a local analysis summary containing audio identity, duration, analysis
settings/tool versions, tempo estimates, beat/onset timestamps in seconds,
candidate section boundaries, and manual corrections. Label inferred sections
and uncertain tempo changes rather than implying ground truth.

librosa does not produce ATS files, infer comfortable reaches, or guarantee a
musically appropriate map. No audio analyzer is bundled. The
[ATS checker CLIs](games/audio-trip/checkers.md) inspect file timing and geometry,
not the song's musical meaning. Do not claim analysis or checks ran unless they
actually did.

## Related project

[synth_auto_map](https://github.com/ayychap/synth_auto_map) demonstrates librosa
guide-note generation, tempo estimates, and optional source separation. Its
README explicitly leaves positioning, hand assignment, walls, and refinement to
the mapper. Its direct Audio Trip conversion runs toward Synth Riders and covers
gems/ribbons only. Treat it as a workflow reference, not an Audio Trip generator;
the inspected source dates to 2023 and may need dependency/API updates.
