# Choreography: musical movement before game objects

Use this guidance as a reusable baseline. Do not repeat a comprehensive web
study for each song. Research further only to resolve a specific missing style,
mechanic or evidence gap. For Audio Trip, also apply the captured
[human-map findings](games/audio-trip/human-map-findings.md).

For real human movement material, use [motion capture](motion-capture.md):
select a permitted, style-matched phrase and adapt coordinated skeletal motion.
Preserve its body intention while aligning it to this recording; do not assume
that sampled wrists or a matching BPM automatically produce choreography.

These are authoring principles, not medical advice or validated safety limits.
Adapt movement to the player, calibration, available space and requested style.

## Build a musical movement score

The unit of design is a phrase: **musical cue + body intention + coordinated
hand paths + rhythm/dynamics + preparation and recovery**. Objects communicate
that phrase; placing varied objects does not itself create a dance.

Before serialization, describe a representative passage in a local score:

| Time / phrase | Musical evidence | Body and hand intention | Rhythm / dynamics | Entry and exit |
| --- | --- | --- | --- | --- |
| Verified or estimated cue | Chosen voice, accent, sustain, break or return | Weight shift, level, torso involvement, hand relationship and path | Subdivision, duration, attack, hold, release | Starting pose, readable preparation and recovery |

Use [audio analysis](audio-analysis.md) and
[song metadata and lyrics](song-metadata.md) to identify sections, foreground
rhythms, vocal phrasing and timing confidence. Distinguish heard/verified cues
from inferred instrument roles and estimated lyric alignment. If listening is
unavailable, say so: feature extraction is not equivalent to hearing the song.

Choose a movement language for the music's style and mood. A relaxed vocal
groove, sharp percussive track and driving dance drop should not share a stock
routine with only density changed. Establish the bodily groove before adding
decorative accents. Lyrics can shape attitude and phrasing without becoming a
keyword-to-pose dictionary or one target per word.

## Develop the phrase across several dimensions

- **Body/action:** weight transfer, torso involvement, lowering/rising, gestures,
  stillness and recovery. Foot placement or hip motion may be encouraged rather
  than enforced by a game that only constrains hands and head.
- **Space:** pathways, levels, direction, size, coordinated side travel and
  cross-body motion. More width alone may leave the player stationary.
- **Dynamics:** light/strong, sustained/sudden, flowing/stopped, acceleration,
  deceleration, tension and release. Energy is not just speed or loudness.
- **Hand relationships:** unison, mirroring, lead/follow, response, counterpoint,
  contrasting heights, or one sustained path against discrete accents.
- **Form:** recognizable motifs, development, contrast, transitions and climax.
  Bring back familiar movement for returning musical material, then vary what
  actually changes in the arrangement.

Select a coherent musical foreground for each phrase. Do not jump between
unrelated spectral peaks note by note, map every sound, or cycle through a
fixed list of motifs every N beats. RMS/BPM alone cannot select choreography.

Keep the pulse comprehensible. Vary spatial spacing and rhythmic groupings
without adding timing jitter merely to avoid regularity. Retain raw analysis
times as evidence, but choose intended musical subdivisions deliberately;
verify genuine off-grid vocal or live-performance exceptions by audition.

Use short, close pickups versus wider accented releases when musically justified.
Let sustained material support curves or holds. Leave room for contrast: if
everything is a large, fast, emphatic gesture, nothing stands out.

## Design the whole transition

Inspect the previous gesture's endpoint, the next preparation, both hands,
head position and intended weight shift together. Flow belongs to sequences,
not isolated coordinates or maximum-distance checks.

- Allow requested crossings, side travel and level changes; do not silently
  clip them all back into separate hand lanes or a chest-height band.
- Separate intentional crossings by height, path or timing where appropriate.
  Distinguish crossing the midline, both hands on one side, and intersecting
  controller paths; they are not the same risk or movement.
- For lowering or crouching, prepare the action, keep targets compatible with
  the lowered posture, and allow a readable exit. A low hand target alone does
  not prove a required squat.
- Coordinate barriers with the intended head/body action and hand paths. Avoid
  walls that contradict an established lean, hide the next target or surprise
  the player. Verify game-specific barrier semantics instead of copying another
  game's offsets or timing prescriptions.
- Inspect complete ribbons, their duration, direction and entry/exit. One hand
  following a ribbon changes which other actions are available during it.
- Avoid unprepared reversals, controller collisions, blind reaches and prolonged
  awkward holds. Choose directional/drum orientations for the actual stroke,
  not one default orientation for every accent.

Ask about restrictions when needed; do not make unsupported reach guarantees.
When constraints are unknown, avoid assuming demanding squats or overhead work.
When the user explicitly requests fuller movement, design supported movement
rather than eliminating the categories they requested.

## Keep code in its supporting role

A script may serialize an authored score, transform time units, inspect geometry
and check files. A small stock-pattern generator is not the choreographer.
Do not substitute random positions, object-type variety, spectral-peak proximity
or numerical validity for musical and bodily intent.

Separate three evaluations:

1. **Technical:** schema, references, times, endpoints and collision candidates.
2. **Choreographic:** musical representation, movement quality, continuity,
   contrast, motif returns, body involvement and readability.
3. **Physical:** actual calibration, comfort, visibility, balance and effort.

Human-map statistics are diagnostic examples, not quotas for crossing rate,
low targets, barrier count or density. More mechanically varied is not necessarily
better, and a technically valid map can still be boring.

## Pilot, then expand

Choose a representative 20–40 second passage that demonstrates the intended
style and body movement, not an intentionally flattened all-gem exercise.
Establish supported event shapes yourself, then test the musical movement score.
Ask about beat/phrase fit, natural flow, body involvement, readability and comfort.

If feedback says boring or ill-fitting, revisit the chosen musical layer, body
intention and transitions. Use the existing findings to diagnose missing
movement; inspect a specific human reference only when needed. Do not answer
with another full-song motif loop, higher density or added mechanics. Expand
after the revised approach has useful playtest feedback, preserving recurring
musical relationships rather than mechanically duplicating the pilot.

Start gently in a clear play area with boundaries enabled. Stop for pain,
dizziness or loss of balance; do not ask the player to push through.

## Sources behind this baseline

- [AQA choreography syllabus](https://www.aqa.org.uk/subjects/dance/gcse/dance-8236/specification/subject-content/choreography): action, dynamics, space, relationships, form and motif development.
- [Perpich / University of Minnesota: Elements of Dance](https://www.elementsofdance.org/): body, action, space, time and energy.
- [Laban/Bartenieff Institute](https://labaninstitute.org/about-lims/): integrated body, effort, space and shape.
- [STEEZY: choreography process](https://www.steezy.co/posts/how-to-choreograph-a-dance): intentional listening, embodied exploration and refinement.
- [STEEZY: house foundations](https://www.steezy.co/posts/what-is-house-dance): style-specific bodily groove, not just decorative hand positions.
- [BSMG: intermediate mapping](https://bsmg.wiki/mapping/intermediate-mapping.html): rhythm choice, emphasis, consistency, momentum and readable body motion. Transfer principles, not Beat Saber-specific mechanics.
- [Witek et al., 2014](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0094446): medium syncopation elicited the strongest movement-desire/pleasure ratings in the tested drum breaks. Supporting groove evidence, not a numerical VR placement formula.

Sources inspected 2026-12-03. Reopen them for a concrete unanswered question,
not as a mandatory research task on each invocation.
