# Working in this repository

This repository contains public, harness-independent agent skills.

- Put each skill in `skills/<skill-name>/` with a `SKILL.md` entry point.
- Use kebab-case for names and Markdown filenames, except conventional entry
  points such as `SKILL.md`, `README.md`, and `AGENTS.md`.
- Use `skill-creator` when authoring or modifying skills.
- Keep entry points short. Put game formats, installation details, and research
  in referenced files with clear conditions for loading them.
- Cross-reference other skills by name, not machine-specific installation paths.
- Cite primary sources for game workflows. Label community observations and
  version-dependent assumptions separately.
- Do not invent file schemas, controller mappings, headset support, or test results.
- Keep private paths, credentials, personal audio, and game exports out of Git.
  Use `workspace/` for local work; inspect the staged diff before publishing.
- Add a game reference only after researching its actual authoring/import format.
- Validate frontmatter, local links, and evaluation data after skill changes.
  Real game import and headset playtesting are separate checks.
