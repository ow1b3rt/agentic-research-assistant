"""Validate a version 1 research study and its provenance links."""

import argparse
import json
from pathlib import Path


FIELDS = {
    "sources": ("title", "identifier", "version", "status"),
    "experiments": (
        "hypothesis", "baseline", "metric", "command", "commit",
        "dataset_version", "environment",
    ),
    "results": ("experiment_id", "value", "artifact"),
    "evidence": ("locator", "summary"),
    "claims": ("text", "status"),
}
RELATIONS = {"supports", "contradicts", "contextualizes"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def required_text(record, field, label):
    value = record.get(field)
    require(isinstance(value, str) and value.strip(), f"{label}.{field} needs text")
    return value


def index_records(study, collection, fields):
    rows = study.get(collection)
    require(isinstance(rows, list), f"{collection} must be an array")
    records = {}
    for index, row in enumerate(rows):
        label = f"{collection}[{index}]"
        require(isinstance(row, dict), f"{label} must be an object")
        record_id = required_text(row, "id", label)
        require(record_id not in records, f"Duplicate {collection} ID: {record_id}")
        for field in fields:
            required_text(row, field, record_id)
        records[record_id] = row
    return records


def validate(study):
    require(isinstance(study, dict), "Study must be an object")
    version = study.get("schema_version")
    require(type(version) is int and version == 1, "Expected schema_version 1")
    required_text(study, "question", "study")
    required_text(study, "protocol", "study")
    records = {
        name: index_records(study, name, fields) for name, fields in FIELDS.items()
    }
    for source_id, source in records["sources"].items():
        require(source["status"] in {"candidate", "verified"}, f"{source_id}: invalid status")
    for experiment_id, experiment in records["experiments"].items():
        require(type(experiment.get("seed")) is int, f"{experiment_id}: expected integer seed")
    for result_id, result in records["results"].items():
        require(
            result["experiment_id"] in records["experiments"],
            f"{result_id}: unknown experiment",
        )

    eligible_evidence = set()
    for evidence_id, evidence in records["evidence"].items():
        references = [key for key in ("source_id", "result_id") if key in evidence]
        require(len(references) == 1, f"{evidence_id}: expected one source or result")
        reference = references[0]
        target = required_text(evidence, reference, evidence_id)
        if reference == "result_id":
            require(target in records["results"], f"{evidence_id}: unknown result")
            eligible_evidence.add(evidence_id)
        else:
            source = records["sources"].get(target)
            require(source is not None, f"{evidence_id}: unknown source")
            if source["status"] == "verified":
                eligible_evidence.add(evidence_id)

    for claim_id, claim in records["claims"].items():
        require(claim["status"] in {"draft", "reviewed"}, f"{claim_id}: invalid status")
        links = claim.get("links")
        require(isinstance(links, list), f"{claim_id}.links must be an array")
        has_support = False
        for link in links:
            require(isinstance(link, dict), f"{claim_id}: link must be an object")
            target = required_text(link, "evidence_id", claim_id)
            relation = required_text(link, "relation", claim_id)
            require(target in records["evidence"], f"{claim_id}: unknown evidence {target}")
            require(relation in RELATIONS, f"{claim_id}: invalid relation {relation}")
            if relation == "supports" and target in eligible_evidence:
                has_support = True
        if claim["status"] == "reviewed":
            require(has_support, f"{claim_id}: reviewed claims need verified source or result support")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    args = parser.parse_args()
    try:
        validate(json.loads(args.study.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{args.study}: {error}\n")
    print(f"Valid study: {args.study}")


if __name__ == "__main__":
    main()
