# Song metadata and lyric timing

The agent owns song setup. Fill title, artist, audio reference, duration, tempo,
and supported game metadata; do not make the user enter fields or record sample
movements just to start authoring. Ask only for information that cannot be
reliably obtained, such as ambiguous song identity or player preferences.

## Identify and prepare the recording

- Inspect tags and the actual decoded audio. For an authorized URL download,
  retain downloader metadata locally; title, uploader, and description can help
  identify the track. The uploader is not necessarily the artist.
- Corroborate title, artist credits, and recording/version with the source.
  Preserve remix/edit/live distinctions. Do not copy video-title decoration
  into song metadata or invent missing credits.
- Measure duration and codec from the final playable file. Infer BPM, timing
  offset, and tempo sections from that file, not just a published BPM value.
- Populate the game's supported fields yourself using its current schema.
  Preserve established author/account identity and unknown fields. Do not
  invent account identifiers, song hashes, or undocumented metadata defaults.

## Obtain lyrics when relevant

For vocal music, look for lyrics and synchronized timing before choosing
movement. Start with the supplied recording's description or captions, then
search a matching lyric source if needed. Keep retrieved lyrics and transcripts
in the temporary workspace, not in this public skill repository.

For YouTube, try subtitles alongside the existing audio download:

```sh
yt-dlp --write-subs --write-auto-subs --sub-langs en --skip-download "URL"
```

Use the song's language rather than assuming English. This requests both manual
and automatic captions when available; it does not guarantee they exist or
contain sung words. Check output files, language, cue times, and content. Do not
use live-chat subtitles as lyrics. A successful command with no subtitle file
is not successful lyric retrieval.

Other options include synchronized LRC/TTML lyrics or a permitted local
transcription/alignment tool. For example, LRCLIB can be searched by public song
title and artist at `https://lrclib.net/api/search`; inspect the actual response
schema before selecting a recording. Do not upload audio for transcription
without approval or install a model/environment without agreement.

## Check alignment, not just availability

1. Match the precise recording/remix/edit and compare durations.
2. Distinguish plain lyrics, line-timed lyrics, word-timed lyrics, and estimated
   transcription. Line timestamps do not establish word-level alignment.
3. Compare vocal entries, repeated hooks, pauses, and the ending with the actual
   audio. Correct a known constant offset; edits or inserted silence may require
   piecewise alignment instead. Resolve conflicting line/word timings rather
   than treating a word-sync flag as proof.
4. Label community timing and inferred boundaries as estimates until checked.
   Do not invent exact word timestamps when only plain or line-timed lyrics exist.
5. Use lyric meaning and phrasing to inform gestures: anticipation, a pull-in,
   release, question/answer, held motion, or a repeated hook signature. Do not
   place one target per word or convert the transcript into uniform beats.

If no reliable lyric timing is available, use verified audio accents and phrase
structure, explain that limitation, and keep lyric-based gestures at a suitably
coarse level. Do not claim to have heard or aligned audio that was not analyzed.

Lyrics guide authoring; displaying full lyrics inside the game or redistributing
transcripts is not part of the task unless requested and permitted.
