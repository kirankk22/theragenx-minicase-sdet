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


def compare_value(expected, predicted, counts, high_confidence_issues,
                  path, confidence=None):
    """Compare one expected value against one extracted value."""

    if expected is None and predicted is None:
        counts["paired_absent"] += 1
        return "paired_absent"

    if expected is not None and predicted is None:
        counts["missing"] += 1
        return "missing"

    if expected is None and predicted is not None:
        counts["extra"] += 1
        if confidence == "High":
            high_confidence_issues.append({
                "type": "extra",
                "field": path,
                "expected": None,
                "predicted": predicted,
                "confidence": confidence,
            })
        return "extra"

    if expected == predicted:
        counts["correct"] += 1
        return "correct"

    counts["wrong"] += 1
    if confidence == "High":
        high_confidence_issues.append({
            "type": "wrong",
            "field": path,
            "expected": expected,
            "predicted": predicted,
            "confidence": confidence,
        })
    return "wrong"


def score_report(expected, extraction):
    """Score one report. Events are paired one-to-one by normalized term."""

    counts = new_counts()
    high_confidence_issues = []
    fields = extraction.get("fields", {})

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
        )

    expected_events = expected.get("events", [])
    predicted_events = fields.get("events", [])

    # Queue predictions by normalized term so duplicate terms are paired
    # one-to-one, without relying on event array order.
    predictions_by_term = defaultdict(deque)

    for event in predicted_events:
        term = unwrap(event.get("term"))
        key = normalize_term(term)
        predictions_by_term[key].append(event)

    matched_expected = []

    for expected_event in expected_events:
        expected_term = expected_event.get("term")
        key = normalize_term(expected_term)
        queue = predictions_by_term.get(key)

        if queue:
            predicted_event = queue.popleft()
            matched_expected.append(expected_event)

            for field in EVENT_FIELDS:
                extracted = predicted_event.get(field)
                compare_value(
                    expected_event.get(field),
                    unwrap(extracted),
                    counts,
                    high_confidence_issues,
                    f"events[{expected_term}].{field}",
                    confidence_of(extracted),
                )
        else:
            # An unmatched expected event contributes missing values.
            for field in EVENT_FIELDS:
                value = expected_event.get(field)
                if value is not None:
                    counts["missing"] += 1

    # Remaining predictions are unmatched extra events.
    for queue in predictions_by_term.values():
        while queue:
            predicted_event = queue.popleft()

            for field in EVENT_FIELDS:
                extracted = predicted_event.get(field)
                predicted = unwrap(extracted)

                if predicted is not None:
                    counts["extra"] += 1

                    if confidence_of(extracted) == "High":
                        high_confidence_issues.append({
                            "type": "extra",
                            "field": f"events.extra.{field}",
                            "expected": None,
                            "predicted": predicted,
                            "confidence": "High",
                        })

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
        "score": score,
        "denominator": denominator,
        "high_confidence_issues": high_confidence_issues,
    }
