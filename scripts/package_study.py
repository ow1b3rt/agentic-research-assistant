"""Build a review package from a v1 study and its research log."""

import argparse
import csv
import io
import json
import re
from pathlib import Path

from scripts.validate import require, required_text, validate


def rows(log, key, fields):
    records = log.get(key)
    require(isinstance(records, list), f"review.{key} must be an array")
    for index, record in enumerate(records):
        label = f"{key}[{index}]"
        require(isinstance(record, dict), f"{label} must be an object")
        for field in fields:
            required_text(record, field, label)
    return records


def render_csv(fields, records):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()


def markdown_table(fields, records):
    def escape(value):
        return str(value).replace("|", "\\|").replace("\r", "").replace("\n", " ")

    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    lines.extend("| " + " | ".join(escape(row.get(field, "")) for field in fields) + " |" for row in records)
    return "\n".join(lines) + "\n"


def bibliography(references):
    def escape(value):
        specials = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
        return "".join(
            specials.get(char, "\\" + char if char in "{}%&#_$" else char)
            for char in value.replace("\n", " ").replace("\r", "")
        )

    entries = []
    for ref in references:
        fields = {
            "title": ref["title"],
            "author": ref.get("author", ""),
            "year": ref.get("year", ""),
            "doi": ref.get("doi", ""),
            "url": ref.get("url", ""),
            "howpublished": ref["version"],
        }
        body = ",\n".join(f"  {key} = {{{escape(value)}}}" for key, value in fields.items() if value)
        entries.append("@misc{" + ref["id"] + ",\n" + body + "\n}")
    return "\n\n".join(entries) + ("\n" if entries else "")


def build_package(study, log, *, check_complete=False):
    validate(study)
    require(isinstance(log, dict), "Review log must be an object")
    protocol_fields = ("review_type", "scope", "inclusion", "exclusion", "stopping_rule")
    for field in protocol_fields:
        required_text(log, field, "review")
    require(log["review_type"] in {"targeted", "systematic"}, "Unknown review type")
    search_fields = ("id", "date", "source", "query", "limits", "outcome")
    screening_fields = ("source_id", "search_id", "decision", "reason")
    audit_fields = ("claim_id", "reviewer", "verdict", "rationale")
    searches = rows(log, "searches", search_fields)
    screening = rows(log, "screening", screening_fields)
    audits = rows(log, "audits", audit_fields)
    gap_fields = ("question", "impact", "next_evidence")
    gaps = rows(log, "gaps", gap_fields)

    sources = {source["id"]: source for source in study["sources"]}
    claims = {claim["id"]: claim for claim in study["claims"]}
    evidence = {record["id"]: record for record in study["evidence"]}
    search_ids = {row["id"] for row in searches}
    require(len(search_ids) == len(searches), "Duplicate search ID")
    dispositions = {}
    for row in screening:
        source_id = row["source_id"]
        require(source_id in sources, f"Unknown screened source: {source_id}")
        require(row["search_id"] in search_ids, f"Unknown search: {row['search_id']}")
        require(source_id not in dispositions, f"Duplicate screening decision: {source_id}")
        require(row["decision"] in {"include", "exclude", "pending"}, f"{source_id}: invalid screening decision")
        if row["decision"] == "include":
            require(sources[source_id]["status"] == "verified", f"{source_id}: included source must be verified")
        dispositions[source_id] = row["decision"]

    audited = {}
    for row in audits:
        claim_id = row["claim_id"]
        require(claim_id in claims, f"Unknown audited claim: {claim_id}")
        require(claim_id not in audited, f"Duplicate audit: {claim_id}")
        require(row["verdict"] in {"supported", "qualified", "open"}, f"{claim_id}: invalid audit verdict")
        audited[claim_id] = row

    references = []
    for source in study["sources"]:
        source_id = source["id"]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", source_id), f"Invalid citation key: {source_id}")
        for field in ("author", "year", "doi", "url"):
            if field in source:
                required_text(source, field, source_id)
        ref = {**source, "decision": dispositions.get(source_id, "unscreened")}
        if "url" not in ref and source["identifier"].startswith(("https://", "http://")):
            ref["url"] = source["identifier"]
        references.append(ref)

    matrix = []
    for claim_id, claim in claims.items():
        audit = audited.get(claim_id, {})
        if check_complete:
            require(audit, f"{claim_id}: missing audit")
            if audit["verdict"] == "open":
                require(claim["status"] == "draft", f"{claim_id}: open claim must remain draft")
            else:
                require(claim["status"] == "reviewed", f"{claim_id}: supported or qualified claim must be reviewed")

        for link in claim["links"] or [{}]:
            item = evidence.get(link.get("evidence_id"), {})
            source_id = item.get("source_id", "")
            if check_complete and source_id and audit["verdict"] != "open":
                require(dispositions.get(source_id) == "include", f"{claim_id}: linked source {source_id} must be included")
            matrix.append({
                "claim_id": claim_id, "claim": claim["text"], "status": claim["status"],
                "verdict": audit.get("verdict", "unaudited"), "reviewer": audit.get("reviewer", ""),
                "rationale": audit.get("rationale", ""), "relation": link.get("relation", ""),
                "evidence_id": link.get("evidence_id", ""), "source_id": source_id,
                "result_id": item.get("result_id", ""), "locator": item.get("locator", ""),
                "evidence_summary": item.get("summary", ""),
            })

    if check_complete:
        require(searches and sources, "Completion needs a recorded search and screened sources")
        require(claims, "Completion needs at least one claim")
        require(dispositions.keys() == sources.keys(), "Every source needs a screening decision")
        require("pending" not in dispositions.values(), "Pending screening decisions remain")
        required_text(log, "coverage_assessment", "review")
        if any(row["verdict"] == "open" for row in audits):
            require(gaps, "Open claims require explicit evidence gaps")

    matrix_fields = (
        "claim_id", "claim", "status", "verdict", "reviewer", "rationale",
        "relation", "evidence_id", "source_id", "result_id", "locator", "evidence_summary",
    )
    reference_fields = ("id", "title", "author", "year", "version", "identifier", "doi", "url", "status", "decision")
    overview = "# Search and screening\n\n" + "\n".join(
        f"- **{field.replace('_', ' ').capitalize()}** — {log[field]}" for field in protocol_fields
    )
    overview += "\n\n" + str(log.get("coverage_assessment", "Coverage assessment pending.")) + "\n\n"
    overview += "## Search log\n\n" + markdown_table(search_fields, searches)
    overview += "\n## Screening decisions\n\n" + markdown_table(screening_fields, screening)
    overview += "\n## Evidence gaps\n\n" + markdown_table(gap_fields, gaps)
    return {
        "CLAIM_MATRIX.md": "# Claim matrix\n\n" + markdown_table(matrix_fields, matrix),
        "claim-matrix.csv": render_csv(matrix_fields, matrix),
        "references.csv": render_csv(reference_fields, references),
        "references.bib": bibliography([ref for ref in references if ref["decision"] == "include"]),
        "SEARCH.md": overview,
        "search-log.csv": render_csv(search_fields, searches),
        "screening.csv": render_csv(screening_fields, screening),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--check-complete", action="store_true", help="Require screening, coverage and audits")
    args = parser.parse_args()
    try:
        study = json.loads(args.study.read_text(encoding="utf-8-sig"))
        review = json.loads(args.review.read_text(encoding="utf-8-sig"))
        package = build_package(study, review, check_complete=args.check_complete)
        require(
            not any((args.out / name).resolve() in {args.study.resolve(), args.review.resolve()} for name in package),
            "Output path collides with an input file",
        )
        args.out.mkdir(parents=True, exist_ok=True)
        for name, content in package.items():
            (args.out / name).write_text(content, encoding="utf-8", newline="")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Research package: {error}\n")
    print(f"Wrote {len(package)} review artifacts to {args.out}")


if __name__ == "__main__":
    main()
