import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import requests

from tests.evaluation.scoring import score_report


BASE_URL = os.environ.get("MINICASE_BASE_URL", "http://127.0.0.1:8000")
TOKEN = "reviewer-token-7f3a"
DOCUMENTS = Path("documents")
EXPECTED = Path("expected")
OUTPUT = Path("evidence/extractor")

RUNS = 3
TIMEOUT = 60


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def add_counts(total, current):
    for key, value in current.items():
        total[key] += value


def evaluate_run(run_number):
    run_dir = OUTPUT / f"run-{run_number}"
    run_dir.mkdir(parents=True, exist_ok=True)

    totals = defaultdict(int)
    report_scores = {}
    all_high_confidence_issues = []
    reports = []

    for index in range(1, 11):
        report_name = f"doc-{index:02d}"
        document_path = DOCUMENTS / f"{report_name}.txt"
        expected_path = EXPECTED / f"{report_name}.json"

        report_text = document_path.read_text()
        expected = json.loads(expected_path.read_text())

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

        if "fields" not in extraction:
            raise RuntimeError(
                f"Run {run_number}, {report_name}: "
                "Response has no fields object"
            )

        result = score_report(expected, extraction)
        add_counts(totals, result["counts"])

        report_scores[report_name] = {
            "score": result["score"],
            "denominator": result["denominator"],
            "counts": result["counts"],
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
            f"Run {run_number}/3 | {report_name} | "
            f"score={result['score']} | "
            f"counts={result['counts']}"
        )

    denominator = (
        totals["correct"]
        + totals["wrong"]
        + totals["missing"]
        + totals["extra"]
    )

    overall_score = (
        totals["correct"] / denominator
        if denominator
        else None
    )

    summary = {
        "run": run_number,
        "reports_evaluated": len(reports),
        "reports": reports,
        "counts": dict(totals),
        "denominator": denominator,
        "score": overall_score,
        "report_scores": report_scores,
        "high_confidence_wrong_or_extra_predictions":
            all_high_confidence_issues,
    }

    save_json(OUTPUT / f"run-{run_number}-summary.json", summary)

    print(f"\nRUN {run_number} SUMMARY")
    print(json.dumps(summary, indent=2))

    return summary


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    summaries = []

    for run_number in range(1, RUNS + 1):
        summaries.append(evaluate_run(run_number))

    valid_scores = [
        item["score"]
        for item in summaries
        if item["score"] is not None
    ]

    observed_range = {
        "minimum": min(valid_scores) if valid_scores else None,
        "maximum": max(valid_scores) if valid_scores else None,
    }

    final_summary = {
        "total_api_calls": RUNS * 10,
        "runs_completed": len(summaries),
        "reports_per_run": 10,
        "run_scores": {
            f"run-{item['run']}": item["score"]
            for item in summaries
        },
        "observed_score_range": observed_range,
        "run_summaries": [
            f"run-{item['run']}-summary.json"
            for item in summaries
        ],
    }

    save_json(OUTPUT / "overall-summary.json", final_summary)

    print("\n========== OVERALL EXTRACTOR EVALUATION ==========")
    print(json.dumps(final_summary, indent=2))
    print(f"\nEvidence saved under: {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"EVALUATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
