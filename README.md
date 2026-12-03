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

The starter validates evidence links and review state locally. Live source connectors, experiment execution, and manuscript rendering are roadmap items.

## Build the research package

    python -m scripts.package_study examples/study.json examples/review.json --out artifacts/example --check-complete

For a real study, start from the [research method](docs/RESEARCH_METHOD.md), write a report, and keep the evidence ledger and review log beside it. The command generates Markdown and CSV claim matrices, a references CSV and BibTeX bibliography, and search and screening logs. Run it with completion checking before calling a review finished. See the example JSON files for the input format.
