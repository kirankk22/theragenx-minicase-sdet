
import re
from collections import defaultdict, deque

SCALAR_FIELDS = ("receipt_date", "reporter_type", "patient_age")
EVENT_FIELDS = ("term", "serious", "onset_date")


def normalize_term(value):
    """Normalize case and whitespace, but preserve punctuation."""
    if value is None:
        return None
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def unwrap(extracted):
    """Extract the value from an API ExtractedValue object."""
    if isinstance(extracted, dict) and "value" in extracted:
        return extracted["value"]
    return None


def confidence_of(extracted):
    if isinstance(extracted, dict):
        return extracted.get("confidence")
    return None


def new_counts():
    return {
        "correct": 0,
        "wrong": 0,
        "missing": 0,
        "extra": 0,
        "paired_absent": 0,
    }


def compare_value(
    expected,
    predicted,
    counts,
    high_confidence_issues,
    path,
    confidence=None,
    field_counts=None,
):
    """Compare values and update pooled and optional per-field counts."""

    def increment(category):
        counts[category] += 1

        if field_counts is not None:
            field_counts[category] += 1

    if expected is None and predicted is None:
        increment("paired_absent")
        return "paired_absent"

    if expected is not None and predicted is None:
        increment("missing")
        return "missing"

    if expected is None and predicted is not None:
        increment("extra")

        if confidence == "High":
            high_confidence_issues.append({
                "type": "extra",
                "field": path,
                "expected": None,
                "predicted": predicted,
                "confidence": confidence,
            })

        return "extra"

    # Strict type comparison: False must not equal integer 0.
    if type(expected) is type(predicted) and expected == predicted:
        increment("correct")
        return "correct"

    increment("wrong")

    if confidence == "High":
        high_confidence_issues.append({
            "type": "wrong",
            "field": path,
            "expected": expected,
            "predicted": predicted,
            "confidence": confidence,
        })

    return "wrong"


def calculate_score(counts):
    """Calculate accuracy, excluding paired-absent values."""

    denominator = (
        counts["correct"]
        + counts["wrong"]
        + counts["missing"]
        + counts["extra"]
    )

    score = (
        counts["correct"] / denominator
        if denominator
        else None
    )

    return {
        "counts": counts,
        "denominator": denominator,
        "score": score,
    }


def score_report(expected, extraction):
    """Score one report using one-to-one event matching by normalized term."""

    counts = new_counts()
    high_confidence_issues = []

    # Separate counters for every scalar and event field.
    field_counts = {
        field: new_counts()
        for field in (*SCALAR_FIELDS, *EVENT_FIELDS)
    }

    fields = extraction.get("fields", {})

    # Score scalar fields.
    for field in SCALAR_FIELDS:
        extracted = fields.get(field)
        predicted = unwrap(extracted)

        compare_value(
            expected.get(field),
            predicted,
            counts,
            high_confidence_issues,
            field,
            confidence_of(extracted),
            field_counts[field],
        )

    expected_events = expected.get("events", [])
    predicted_events = fields.get("events", [])

    # Queue predictions by normalized term.
    # This pairs duplicate terms one-to-one without relying on array order.
    predictions_by_term = defaultdict(deque)

    for event in predicted_events:
        term = unwrap(event.get("term"))
        key = normalize_term(term)
        predictions_by_term[key].append(event)

    # Match expected events and score their individual fields.
    for expected_event in expected_events:
        expected_term = expected_event.get("term")
        key = normalize_term(expected_term)
        queue = predictions_by_term.get(key)

        if queue:
            predicted_event = queue.popleft()

            for field in EVENT_FIELDS:
                extracted = predicted_event.get(field)

                compare_value(
                    expected_event.get(field),
                    unwrap(extracted),
                    counts,
                    high_confidence_issues,
                    f"events[{expected_term}].{field}",
                    confidence_of(extracted),
                    field_counts[field],
                )

        else:
            # Unmatched expected event: count non-null expected values as missing.
            for field in EVENT_FIELDS:
                value = expected_event.get(field)

                if value is not None:
                    counts["missing"] += 1
                    field_counts[field]["missing"] += 1

    # Remaining predictions are unmatched extra events.
    for queue in predictions_by_term.values():
        while queue:
            predicted_event = queue.popleft()

            for field in EVENT_FIELDS:
                extracted = predicted_event.get(field)
                predicted = unwrap(extracted)

                if predicted is not None:
                    counts["extra"] += 1
                    field_counts[field]["extra"] += 1

                    if confidence_of(extracted) == "High":
                        high_confidence_issues.append({
                            "type": "extra",
                            "field": f"events.extra.{field}",
                            "expected": None,
                            "predicted": predicted,
                            "confidence": "High",
                        })

    # Calculate pooled and per-field scores.
    pooled_result = calculate_score(counts)

    per_field = {
        field: calculate_score(field_count)
        for field, field_count in field_counts.items()
    }

    return {
        "counts": counts,
        "score": pooled_result["score"],
        "denominator": pooled_result["denominator"],
        "per_field": per_field,
        "high_confidence_issues": high_confidence_issues,
    }
