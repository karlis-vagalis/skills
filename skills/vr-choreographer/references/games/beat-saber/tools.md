# Beat Saber automapping tools

These are candidates for future Beat Saber workflows, not Audio Trip exporters.
This skill does not yet document a complete Beat Saber authoring/import adapter.
Verify current game formats and import requirements before adding one.

| Tool | Role | Requirements and limits |
| --- | --- | --- |
| [InfernoSaber](https://github.com/fred-brenner/InfernoSaber---BeatSaber-Automapper) | Local Beat Saber automapping with adjustable difficulty, application entry points, and pretrained-model options. | The current default v2 pipeline requires configured local model assets; missing assets fail explicitly. Legacy v1 presets download models on first use. Pinokio installation is documented, but requires approval. |
| [beat-weaver](https://github.com/asfilion/beat-weaver) | Local audio-to-Beat-Saber-v2 generation using a Conformer/Transformer model; useful research into constrained output and evaluation. | Requires a model checkpoint. The documented workflow includes dataset preparation and training; training calls for NVIDIA/CUDA resources. Do not present it as a verified turnkey pretrained install. |

Prefer a short test map before full-song generation. Evaluate timing, hand
transitions, density, obstacles, and actual gameplay rather than relying on
structural validity or training metrics. Beat Saber saber directions and grid
placements do not translate directly into Audio Trip dance mechanics.

Both repositories declare MIT licenses; model assets, music, and training
datasets may have separate terms. Do not automatically download datasets,
extract game content, install environments, or fetch large model assets.

Sources checked 2026-12-03: linked repository READMEs and InfernoSaber's
[generation setup](https://github.com/fred-brenner/InfernoSaber---BeatSaber-Automapper/blob/main_app/docs/generation-v2.md).
No models, training, generation, or game import were run for this skill.
