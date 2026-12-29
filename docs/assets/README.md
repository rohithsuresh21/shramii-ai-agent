# Documentation visuals

These illustrations describe the actual project boundaries and are maintained as source-controlled Graphviz DOT files.

| Asset | Source |
| --- | --- |
| `cover.png` | `cover.dot` |
| `architecture.png` | `architecture.dot` |
| `booking-lifecycle.png` | `booking-lifecycle.dot` |

Regenerate the diagrams with Graphviz:

```bash
dot -Tpng -Gdpi=125 docs/assets/cover.dot -o docs/assets/cover.png
dot -Tpng -Gdpi=125 docs/assets/architecture.dot -o docs/assets/architecture.png
dot -Tpng -Gdpi=125 docs/assets/booking-lifecycle.dot -o docs/assets/booking-lifecycle.png
```

The diagram sources allow contributors to update the illustrations when routing or storage behavior changes. Keep labels readable at normal GitHub README width.

## Master README illustrations

The root README uses three custom illustrations rendered by `render_readme.py`:
- `readme-hero.png`: project cover and conceptual interaction.
- `readme-scenario.png`: actual before/after schedule from a mock-mode execution.
- `readme-architecture.png`: system boundaries and responsibilities.

Regenerate from the repository root with `python -m docs.assets.render_readme`.
The script uses Pillow and the project runtime; the exact typography uses Space Grotesk
and DM Mono when available, with a DejaVu fallback.
