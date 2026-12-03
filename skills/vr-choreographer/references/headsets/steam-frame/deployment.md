# Steam Frame deployment

Read the game reference separately for its formats, application ID, and content
directories. Confirm whether the game runs on a separate PC or in another
execution environment; do not infer native support from the headset name.

## Identify the game host

Confirm where the game process runs and which OS and user account own its data.
A headset receiving a stream is not the deployment destination: install custom
content on the game host.

- **Windows:** resolve the game's documented content path for the account running
  the game, not necessarily the account used to prepare the files.
- **Linux/Proton:** locate the game's actual compatibility prefix using the
  application ID from the game reference. Find the Windows profile and resolve
  the game's content path inside that prefix. Do not assume a universal Steam
  library location or infer compatibility merely because a prefix exists.
- **On-device or other execution:** first verify the game's support, runtime,
  and actual storage location. Do not invent a headset filesystem path.

## SSH discovery

Use the user's SSH configuration or confirmed device address and account.
If a guessed hostname fails, inspect local discovery rather than repeatedly
retrying it: SteamOS devkit advertisements may expose `_steamos-devkit._tcp`
and a `login` value. Verify that the device is the intended headset. Do not
assume the login is `steam`, disable host-key checks, change authentication,
or publish discovered addresses/account details in this repository.

An observed setup ran Audio Trip on the headset using Proton 11 (ARM64).
This establishes that on-device execution is possible in that setup, not
native Linux support or compatibility for every device/game version.

## Deploy and check

Show the resolved destination, request approval, and back up files outside the
game's scanned content directory. For revisions, replace the same choreography
and song file instead of adding versioned menu entries. Check the current file
has not changed since retrieval, stage and atomically replace it, then verify
checksums. Preserve unrelated content. If the game is running, explain that it
may need a restart/reload and avoid editing against a stale in-memory copy.
Confirm the game can read it and then test playback through the actual headset.

Keep file import, runtime compatibility, controller bindings, and physical
playtesting as separate checks. Do not invent model-specific bindings.

SSH file deployment and user playback of custom Audio Trip choreography were
observed in that setup. Controller bindings, calibrated movement bounds, and
musical quality still need their own checks. Inspect the user's current runtime
and paths before supplying model-specific instructions.
