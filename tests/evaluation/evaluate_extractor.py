
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import requests

from tests.evaluation.scoring import (
    SCALAR_FIELDS,
    EVENT_FIELDS,
    score_report,
)


BASE_URL = os.environ.get("MINICASE_BASE_URL", "http://127.0.0.1:8000")
TOKEN = "reviewer-token-7f3a"

DOCUMENTS = Path("documents")
EXPECTED = Path("expected")
OUTPUT = Path("evidence/extractor")

RUNS = 3
REPORTS_PER_RUN = 10
TIMEOUT = 60

# Proposed release threshold, based on the previously observed
# minimum individual run score of 94.19%.
RELEASE_THRESHOLD = 0.94

ALL_FIELDS = (*SCALAR_FIELDS, *EVENT_FIELDS)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def new_counts():
    return {
        "correct": 0,
        "wrong": 0,
        "missing": 0,
        "extra": 0,
        "paired_absent": 0,
    }


def add_counts(total, current):
    for key, value in current.items():
        total[key] += value


def calculate_score(counts):
    denominator = (
        counts["correct"]
        + counts["wrong"]
        + counts["missing"]
        + counts["extra"]
    )

    return {
        "counts": dict(counts),
        "denominator": denominator,
        "score": (
            counts["correct"] / denominator
            if denominator
            else None
        ),
    }


def calculate_per_field(field_totals):
    return {
        field: calculate_score(counts)
        for field, counts in field_totals.items()
    }


def evaluate_run(run_number):
    run_dir = OUTPUT / f"run-{run_number}"
    run_dir.mkdir(parents=True, exist_ok=True)

    totals = defaultdict(int)
    field_totals = {
        field: new_counts()
        for field in ALL_FIELDS
    }

    report_scores = {}
    all_high_confidence_issues = []
    reports = []

    for index in range(1, REPORTS_PER_RUN + 1):
        report_name = f"doc-{index:02d}"

        document_path = DOCUMENTS / f"{report_name}.txt"
        expected_path = EXPECTED / f"{report_name}.json"

        report_text = document_path.read_text(encoding="utf-8")
        expected = json.loads(
            expected_path.read_text(encoding="utf-8")
        )

        response = requests.post(
            f"{BASE_URL}/extract",
            headers={"Authorization": f"Bearer {TOKEN}"},
            json={"text": report_text},
            timeout=TIMEOUT,
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Run {run_number}, {report_name}: "
                f"HTTP {response.status_code}: {response.text}"
            )

        extraction = response.json()

        if not isinstance(extraction, dict) or "fields" not in extraction:
            raise RuntimeError(
                f"Run {run_number}, {report_name}: "
                "Response has no fields object"
            )

        result = score_report(expected, extraction)

        add_counts(totals, result["counts"])

        for field in ALL_FIELDS:
            add_counts(
                field_totals[field],
                result["per_field"][field]["counts"],
            )

        report_scores[report_name] = {
            "score": result["score"],
            "denominator": result["denominator"],
            "counts": result["counts"],
            "per_field": result["per_field"],
        }

        for issue in result["high_confidence_issues"]:
            all_high_confidence_issues.append({
                "report": report_name,
                **issue,
            })

        evidence = {
            "run": run_number,
            "report": report_name,
            "http_status": response.status_code,
            "expected": expected,
            "extraction": extraction,
            "evaluation": result,
        }

        save_json(run_dir / f"{report_name}.json", evidence)

        reports.append(report_name)

        print(
            f"Run {run_number}/{RUNS} | {report_name} | "
            f"score={result['score']:.4%} | "
            f"counts={result['counts']}"
        )

    run_result = calculate_score(totals)
    per_field_results = calculate_per_field(field_totals)

    summary = {
        "run": run_number,
        "reports_evaluated": len(reports),
        "reports": reports,
        "counts": dict(totals),
        "denominator": run_result["denominator"],
        "score": run_result["score"],
        "per_field": per_field_results,
        "report_scores": report_scores,
        "high_confidence_wrong_or_extra_predictions":
            all_high_confidence_issues,
    }

    save_json(
        OUTPUT / f"run-{run_number}-summary.json",
        summary,
    )

    print(f"\nRUN {run_number} SUMMARY")
    print(json.dumps(summary, indent=2))

    return summary


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    summaries = []

    # Aggregate counters across all three runs.
    overall_totals = defaultdict(int)
    overall_field_totals = {
        field: new_counts()
        for field in ALL_FIELDS
    }

    for run_number in range(1, RUNS + 1):
        summary = evaluate_run(run_number)
        summaries.append(summary)

        add_counts(overall_totals, summary["counts"])

        for field in ALL_FIELDS:
            add_counts(
                overall_field_totals[field],
                summary["per_field"][field]["counts"],
            )

    overall_result = calculate_score(overall_totals)
    overall_per_field = calculate_per_field(overall_field_totals)

    valid_scores = [
        item["score"]
        for item in summaries
        if item["score"] is not None
    ]

    observed_range = {
        "minimum": min(valid_scores) if valid_scores else None,
        "maximum": max(valid_scores) if valid_scores else None,
    }

    overall_score = overall_result["score"]

    release_gate_passed = (
        overall_score is not None
        and overall_score >= RELEASE_THRESHOLD
    )

    final_summary = {
        "total_api_calls": RUNS * REPORTS_PER_RUN,
        "runs_completed": len(summaries),
        "reports_per_run": REPORTS_PER_RUN,
        "overall_counts": dict(overall_totals),
        "overall_denominator": overall_result["denominator"],
        "overall_score": overall_score,
        "per_field": overall_per_field,
        "run_scores": {
            f"run-{item['run']}": item["score"]
            for item in summaries
        },
        "observed_score_range": observed_range,
        "release_threshold": RELEASE_THRESHOLD,
        "release_gate": {
            "passed": release_gate_passed,
            "basis": "Pooled score across all three runs and 30 API calls",
        },
        "run_summaries": [
            f"run-{item['run']}-summary.json"
            for item in summaries
        ],
    }

    save_json(
        OUTPUT / "overall-summary.json",
        final_summary,
    )

    print("\n========== OVERALL EXTRACTOR EVALUATION ==========")
    print(json.dumps(final_summary, indent=2))
    print(f"\nEvidence saved under: {OUTPUT}")

    if not release_gate_passed:
        raise RuntimeError(
            f"Release gate FAILED: pooled score "
            f"{overall_score} is below threshold {RELEASE_THRESHOLD}"
        )

    print(
        f"\nRELEASE GATE PASSED: "
        f"{overall_score:.2%} >= {RELEASE_THRESHOLD:.2%}"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"EVALUATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
