# Design and implementation roadmap

## Architecture

Start with a file-backed workspace and one coordinator. Agents return proposed records, and the coordinator owns writes to the study file. A Git commit provides a reviewable checkpoint. Resume from the latest validated checkpoint after interruption. If independent agents find the same source, deduplicate by canonical identifier and version before assigning an ID. If evidence changes, reopen dependent claims for review. This baseline assumes one study owner, a handful of agents, and project-sized collections. Revisit storage when concurrent writers or slow full-file validation become measurable problems.

## Data contracts

The v1 JSON study is the canonical input to the validator. IDs are stable within a study. The example shows required fields.

| Record | Purpose |
| --- | --- |
| Study | Schema version, question, protocol, and linked collections |
| Source | Title, canonical URL or identifier, version, verification status |
| Experiment | Hypothesis, baseline, metric, command, commit, dataset version, environment, and seed |
| Result | Experiment ID, value and units or interpretation, artifact locator |
| Evidence | Source or result ID, exact locator, and a bounded summary |
| Claim | Draft text, review status, and evidence links marked supports, contradicts, or contextualizes |

Retain UTF-8 Markdown for protocols, search and screening logs, decision notes, and manuscript drafts. Use BibTeX or CSL JSON as generated citation formats. Use CSV for metric tables and store large inputs and outputs in authorized artifact storage. Add checksums to external artifacts when implementing run capture. Keep discovery seeds and verification decisions auditable.

The validator establishes structure and provenance links. Reviewers still check source identity, claim entailment, contradictory findings, and methodological quality.

## Milestones

| Stage | Deliverable | Acceptance evidence |
| --- | --- | --- |
| 1. Offline workflow | Prompts, agents, skills, study format, validator | A synthetic result traces from experiment through evidence to claim, and invalid links fail |
| 2. Research package and discovery | Local query and screening log, claim matrix, reference CSV, and BibTeX export are implemented. A metadata adapter is planned. | The package excludes screened-out references from BibTeX. A future adapter should retain stable IDs when replaying archived queries. |
| 3. Engineering runs | Preregistered manifest, explicit runner, artifact hashing, baseline comparison | An offline fixture replays from a pinned commit and dataset and reports failures alongside results |
| 4. Paper pipeline | Markdown or Quarto draft, claim audit report, bibliography and render | A held-out example renders with valid citations and a reviewer traces every substantive conclusion |
| 5. Evaluation | Compare one coordinator with scoped delegation on the same tasks | Report unsupported-claim rate, citation validity, reproducibility, wall time, and cost |

Start with a metadata adapter such as Crossref for DOI-oriented studies. Add an adapter when the next study needs another index. Keep the data contract independent of the agent runtime. Consider SQLite if indexing or concurrent reads justify it, and a shared database if multiple writers become necessary. Pick manuscript tooling and licensing when the intended venue and distribution model are known.
