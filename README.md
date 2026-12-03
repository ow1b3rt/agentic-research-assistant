# Agentic Research Assistant

A local-first Codex workspace for literature reviews, reproducible engineering experiments, and evidence-linked manuscripts. It generalizes the Precision project’s master prompt, claim matrix, and experiment manifests.

## Start

Run from the repository root with Python 3.11 or later. The starter has no Python dependencies.

    python scripts/validate.py examples/study.json
    python -m unittest discover -s tests -v

Open this directory in Codex and say “Read MASTER_PROMPT.md and start a study on [question]. The intended output is [review, paper, or engineering decision].” Copy the example structure into a new study and replace the synthetic records. Store restricted material outside the repository. The checked-in example demonstrates traceability with a synthetic experiment.

- [Master prompt](MASTER_PROMPT.md) for orchestration and decision gates
- [Design and roadmap](docs/DESIGN.md) for the architecture, model, and implementation stages
- [Agents](.codex/agents) and [skills](.agents/skills) for Codex workflows

The starter validates evidence links and review state locally. Live source connectors, experiment execution, citation export, and manuscript rendering are roadmap items.
