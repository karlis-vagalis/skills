# Findings from human-made Audio Trip maps

Use these findings as an existing authoring baseline, not a requirement to
repeat the research for every song. Consult a specific reference map when a
style, mechanic, or transition needs closer examination.

## What was inspected

A 2026-12-03 study inspected nine packages from the
[ATCD catalog](https://atcd.arnapou.net/songs), their accompanying audio, and
14 difficulty entries containing 12,396 gameplay events including barriers.
The sample covers eight song titles and five mapper credits:

| Song | Mapper | Entries inspected |
| --- | --- | --- |
| Cure For Me | OkDiSpLaY | Regular, Expert |
| Get Ready | OkDiSpLaY | Regular, Expert |
| How Long | LuvinLife | LL Mix - Expert |
| Sweet Dreams (Alan Walker x Imanbek) | LuvinLife | LL - Hard |
| Barbie Girl | Jenaverse | Reg+, Expert, Exp+ |
| Cold Heart (PNAU Remix) | OkDiSpLaY / Chez-moi | Expert / Cardio |
| Don't Start Now | Chez-moi | Regular+ |
| Hung Up | HeidinnSeidr | Regular, Hard |

This is a selected sample, not a quality ranking or representative benchmark.
Barbie Girl Expert and Exp+ share event data, so entries are not all independent.
No reference music, game assets, or choreography sequences are bundled here.

## Findings to apply

### Design coordinated poses, not independent hand lanes

Human examples often place both hands on one side at different heights, move
that working area sideways, or put one hand high across the body while the
other stays low. These relationships can encourage weight transfer and torso
rotation; simply extending each arm farther outward does not.

| Entry | Cross-midline targets | Targets below 0.85 m | Side-offset paired poses |
| --- | ---: | ---: | ---: |
| Cure For Me — Regular | 34.0% | 14.7% | 93 |
| Get Ready — Regular | 22.1% | 37.1% | 183 |
| Don't Start Now — Regular+ | 33.2% | 34.8% | 105 |
| Hung Up — Regular | 37.4% | 44.4% | 224 |

Targets here are hand-object heads, excluding barriers. Cross-midline means
left-hand X > 0 or right-hand X < 0. Side-offset pairs have a simultaneous
left/right target midpoint more than 0.25 m from centre. Heights are reference
coordinates, not player-specific limits or measured squats.

Do not turn these percentages into quotas. Use them to notice missing movement
dimensions. An earlier failed draft had comparable total width but no crossings,
no low targets and no side-offset pairs: width alone missed the problem.

### Let ribbons carry a movement phrase

In Cure For Me Regular, 58 of 77 ribbons have control points on both sides of
centre. Inspect the complete relative control-point path and its duration,
not only the starting position. A curve confined to a tiny hand lane can add
an object type without adding meaningful movement.

Human maps use both coordinated two-hand sweeps and independent roles, such
as one sustained ribbon with separate accents in the opposite hand. Control
points describe spline inputs, not a guaranteed physical trajectory.

### Movement intensity is not object count

The two Cold Heart packages use byte-identical Ogg audio and matching timing
metadata. Chez-moi's Cardio has 512 hand targets versus 575 in OkDiSpLaY's
Expert, but median endpoint-to-next-target distance is about 1.02 m versus
0.63 m, and side-offset pairs occur 140 versus 70 times.

These are different authors and intended difficulties, not a controlled
experiment. They illustrate how fewer objects can describe greater travel.
Do not increase density as the default response to a boring map.

### Preserve metre while varying movement

Several inspected entries place all hand-target starts on quarter-beat
subdivisions or coarser; Don't Start Now Regular+ does so for about 99.3%.
Other examples use finer timing. Their variety comes from coordinated paths,
levels, rhythms and dynamics, not arbitrary millisecond offsets.

Use a verified pulse and deliberate subdivisions. Audition genuine vocal or
live-performance timing exceptions; snapping arbitrary phrase offsets to dense
spectral peaks does not establish a meaningful rhythm.

### Reintroduce motifs when the music returns

Get Ready contains a recurring five-paired-pose chain: high-centre, middle-centre,
left-side, low-centre, right-side. It appears at ten positions in the inspected
Regular map. A paired sequence in Cure For Me returns at 16-beat intervals four
times. These are selected paired moments, not identical complete intervening maps.

Familiar movements help anticipation when familiar musical material returns.
Vary their response when the arrangement changes, not because a pattern-loop
counter advanced. Repetition and musicality are compatible.

### Distinguish encouragement from enforcement

Hung Up Regular has no barrier objects but extensive low, contralateral and
side-offset targets. Those may encourage movement; they do not prove a required
step or squat. For a required head movement, coordinate the barrier with the
hands, preparation and exit. Not every serialized barrier is a meaningful duck:
some reference maps contain unusual or apparently off-area placements.

## What to look out for

- A validator that clips every crossing back to the same-side lane, or removes
  all lowering, can erase the requested dance. Check intended transitions and
  player constraints instead of treating those movement categories as errors.
- Similar horizontal bounds can hide very different body involvement. Inspect
  paired centres, vertical range, ribbon paths, weight-shift cues and recovery.
- More directional gems or mechanics are not automatically more expressive.
  Select their orientation and role for the intended stroke, not a copied default.
- Audio bands are not isolated instruments; harmonic peaks are not word alignment.
- Reference files may contain artifacts or mismatched declared/decoded durations.
  Human authorship is not a safety certificate or a reason to copy a map blindly.
- ATS geometry is not full-body motion capture. Calibration, spline behaviour,
  visibility, musical interpretation and the player's strategy still need testing.

## Developer method

In the [official Choreographer tutorial](https://www.youtube.com/watch?v=OSMn8LsVNIk),
Ashley Cooper describes drafting natural movements at full speed before slowing
down to refine them (around 3:47), mostly using whole/half/quarter beats (4:53),
and authoring barriers by stepping, leaning and ducking with the head (15:10).
Use this body-first method, not the old tutorial's UI as a current specification.
See also [OkDisplay's Cure For Me gameplay](https://www.youtube.com/watch?v=CxogKG6yeOc).
