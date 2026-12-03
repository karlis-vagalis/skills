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

## Deploy and check

Show the resolved destination, request approval, and back up files that would
be replaced. Copy only the intended package; avoid duplicates on retries.
Confirm the game can read it and then test playback through the actual headset.

Keep file import, runtime compatibility, controller bindings, and physical
playtesting as separate checks. Do not invent model-specific bindings.

No Steam Frame-specific compatibility, controller mapping, storage path, or
playback has been verified for this skill. Obtain current documentation or
inspect the user's setup before supplying model-specific instructions.
