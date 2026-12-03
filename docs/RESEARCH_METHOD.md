# Research method and completion criteria

The default is a targeted evidence review. Before searching, record the question, research mode, scope and date range, inclusion and exclusion rules, and what would count as enough coverage. A systematic review needs a research-specific protocol, reproducible database searches, deduplication and screening counts, and explicit reporting of deviations. This tool records evidence for the workflow. It does not certify reporting compliance.

## Search and appraisal

1. Search for authoritative foundations and the closest primary empirical work. Use terminology variants and search by DOI or canonical identifier when available. Search for negative findings, contradictory results, and recent replications. Follow citations backward and forward when the question depends on novelty, historical changes, or completeness.
2. Log searches as run, including dates, database or site, full queries, filters or date limits, and outcomes. Record limits of access or result windows. Never infer database hit counts from the number of records inspected.
3. Deduplicate by identifier and version. Keep screened exclusions and pending records. Verify metadata and record the exact section, table, page, figure, or artifact. Appraise the method, population or deployment, version, and the applicability of each source to the claim. Document inaccessible or conflicting evidence.
4. Revisit coverage before stopping. Compare the sources found against the question’s subparts, search gaps that could change the answer, and state why remaining unknowns cannot be resolved with the available evidence. For a versioned system, record which findings apply to standards, published product descriptions, measured versions, and the current target.

## Deliverables

Write a report with the answer, method, findings, competing explanations, limitations, and open questions. Keep the evidence in study.json and the search, screening, and audit decisions in review.json. Generate the review package into a separate directory with the command in the README.

The package includes Markdown and CSV claim matrices, a reference registry CSV, BibTeX for included sources, a readable search and screening log, and CSV search and screening records. A matrix row identifies a claim–evidence relationship. Open claims without links still get a row. Mark unresolved claims as draft and enter the evidence gaps. The completion check verifies that the review records exist and link correctly. A reviewer must still inspect the evidence and assess coverage and entailment.

Use an independent reviewer when available and record who actually reviewed the claim. If the same researcher performs the review, label it as a self-review. Qualification belongs in the claim text and audit rationale.

## Sources for the workflow

- PRISMA 2020 provides reporting checklists and study-selection flow diagrams for systematic reviews. [PRISMA 2020](https://www.prisma-statement.org/prisma-2020)
- PRISMA-S provides guidance on reporting search sources, strategies, limits, and deduplication. [PRISMA-S](https://www.prisma-statement.org/prisma-search)
