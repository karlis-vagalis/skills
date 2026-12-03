# Human motion capture as choreography material

Use skeletal dance recordings to ground selected phrases in real coordinated
movement rather than inventing unrelated hand targets. This complements the
[movement score](choreography.md) and [human-map findings](games/audio-trip/human-map-findings.md);
it does not replace musical authorship, game adaptation or playtesting.
No rendered avatar is required: numerical joint trajectories can be sufficient.

## Choose a permitted source

These are candidates, not an unrestricted asset library. Inspect the current
terms for the exact download before using a clip. Check motion, music, code,
body-model and derivative-output rights separately. A public GitHub repository,
free download or research license does not imply permission for personal game
content, redistribution or an MIT-licensed derivative. Ask for clarification or
choose another source when the intended use is not clearly permitted.

| Source | Useful material / observed formats | Access and rights caveats |
| --- | --- | --- |
| [Dance Motion Capture Database](https://dancedb.eu/) | Candidate for fitness and dance recordings, including the proposed Zumba/contemporary material | Site access failed certificate-name verification during inspection. Formats, coverage and current terms remain unverified; do not bypass TLS or present them as established. |
| [Motorica Dance Dataset](https://github.com/simonalexanderson/MotoricaDanceDataset) | README describes six hours, eight styles, BVH retargeted to one skeleton, captured at 120 FPS; paired audio availability varies by session | [Terms](https://github.com/simonalexanderson/MotoricaDanceDataset#terms-of-use): research use; obtain consent for non-research/commercial uses. Unauthorized redistribution prohibited. Music explicitly has separate copyright holders; some sessions provide features rather than audio. |
| [AIST++](https://google.github.io/aistplusplus_dataset/) | 1,408 sequences, ten genres; [documented annotations](https://google.github.io/aistplusplus_dataset/download.html) include 17-point 3D keypoints and 24-joint SMPL parameters, at exactly 60 FPS | Check annotation rights separately from the [AIST Dance Video Database terms](https://aistdancedb.ongaaccel.jp/terms_of_use/), API code and SMPL model rights. Exclude the published `ignore_list.txt` sequences. Original video FPS may differ. |
| [FineDance](https://github.com/THUSIGSICLAB/FineDance) | README describes 14.6 hours, 22 genres, 27 dancers; initially linked download is a 7.7-hour subset. Motion is documented as SMPL-H, with paired WAV and music features | [License](https://github.com/THUSIGSICLAB/FineDance/blob/main/LICENSE) permits specified noncommercial research, education and artistic purposes, but prohibits distribution/sharing without permission. Do not equate the full dataset with the available subset or publish converted assets automatically. |
| [SFU / NUS Motion Capture Database](https://mocap.cs.sfu.ca/) | Browsable dance and exercise sequences; BVH, C3D and FBX links for many entries | Homepage states research use, not commercial products or resale, and requests attribution. Confirm intended non-research use and any redistribution before downloading/retargeting. |

Primary pages inspected 2026-12-03. Reuse this catalogue; recheck the selected
source's current terms and format, not a comprehensive new survey per song.
The skill repository's MIT license applies to its own code/text, not these assets.

Select a few relevant clips, not hours of bulk data. Keep downloads, dependencies
and extracted trajectories in the session's unique `/tmp/` workspace. Record
source URL, clip ID, revision/checksum, source time range, source music, license
basis and transformations with the local movement score. State whether motion
was actually retargeted, merely studied, or not used; a source list is not proof
that a deployed map uses MoCap.

## Understand what the file contains

| Representation | Interpret before extracting positions |
| --- | --- |
| BVH | Skeleton hierarchy, offsets, ordered rotation channels, root translation and frame time. Use forward kinematics; rotation-channel values are not wrist coordinates. Joint names, units and axis conventions vary. |
| FBX | Scene/rig/animation container, not a universal joint table. Resolve animation, transforms, units, axes and sampling with an appropriate reader. |
| C3D | Marker trajectories and possibly analog channels. Marker labels are not automatically anatomical joint centres; account for gaps and use a documented joint mapping or reconstruction. |
| NPY / NPZ | Numerical arrays whose dimensions and semantics require dataset documentation. Load ordinary numeric data without pickle support; inspect shape, FPS, units and joint ordering. |
| SMPL / SMPL-H / SMPL-X | Different parametric body models, not interchangeable XYZ arrays. Pose rotations, root translation, scale and model-specific forward kinematics are needed for joint positions. Check required model files/licenses separately. |
| ATS | Game objects and beat times, not a skeleton. Conversion is a lossy authored adaptation, not a file-extension change. |

Some datasets, including AIST++, distribute `.pkl` annotations. Do not unpickle
untrusted downloads or run bundled download/model code blindly. Verify the source
and inspect code; isolate processing where appropriate. Prefer exporting reviewed
numeric arrays for subsequent work. Do not introduce a model-training stack when
reading a few joint trajectories will suffice.

## Extract a whole-body phrase

1. Select a bounded phrase matching the desired style, dynamic and musical role.
   Prefer planted or small-travel, forward-readable material for room-scale VR;
   avoid assuming floorwork, jumps, spins or large travelling steps transfer.
2. Parse once into a coherent frame timeline with joint identities, FPS, units,
   handedness and world positions. Track wrists **and** head, pelvis/root,
   shoulders and feet where available. Root/feet support weight-transfer intent;
   hand trajectories alone cannot prove it.
3. Establish floor, scale and a constant recording-origin/facing transform.
   Preserve the phrase's animated root travel and torso relationships. Recentring
   or rotating every frame independently can erase weight shifts and rotations.
   Adapt excessive travel deliberately; do not silently flatten all body movement.
4. Identify preparation, support/weight changes, action, accents, holds and
   recovery. Use the paired source music to understand the gesture's timing.
   Choose a short coherent motif rather than splicing disconnected wrist samples.
5. Fit that motif to the target song's actual phrase and selected musical layer.
   Align corresponding accents and complete cycles, not BPM alone. Retime the
   entire body with one clock; preserve contact/support phases and review changed
   velocities. A tempo match does not establish style, lyric or phrase fit.
6. Blend entry and exit with neighbouring authored gestures. Preserve purposeful
   asymmetry, crossings, levels and body travel; inspect discontinuities before
   translating them into game objects.

## Adapt to Audio Trip

Use [current ATS semantics](games/audio-trip/format.md), confirmed event examples,
and the player's calibration. Convert units/axes once, mapping anatomical left
and right correctly. Reference-dancer coordinates are not universal player reach.

| Skeletal evidence | Possible game expression, subject to musical/game review |
| --- | --- |
| Wrist position at a selected musical accent | Gem, not one gem per captured frame |
| Continuous purposeful wrist trajectory | Ribbon simplified into supported, musically timed control points; preserve its full duration and shape |
| Intentional punch / strong percussive action | Drum only when sound and movement warrant it; derive a supported orientation from the intended stroke, not speed alone |
| Head lowering with compatible body preparation | Potential duck cue after confirming barrier geometry, lower hand paths and recovery; low pelvis/wrists alone do not prove a squat |
| Coordinated head/root lateral movement | Potential side-dodge cue after confirming geometry; do not turn every weight shift into a barrier |
| Alternating or coordinated arm swings | A readable gem/ribbon phrase preserving hand relationships and the bodily groove |

Projecting 3D hands to a 2D arrival plane discards depth. Hands separated in the
recording can collide after projection; forward punches can lose their meaning.
Review both complete paths and transitions, then deliberately adapt or reject the
phrase. Do not fix every issue by deleting crossings or clipping low positions.

Check timing/endpoints, same-hand overlap, path clearances, speeds and compatible
head/body cues. Separate approximate geometric findings from game-spline and
physical verification. Playtest a representative passage before propagating it.
Human source motion is neither a safety certificate nor evidence that an adapted
map fits a different recording.
