
from tests.evaluation.scoring import score_report


def wrapped(value, confidence="High"):
    return {"value": value, "confidence": confidence}


def test_false_zero_null_and_correct_values():
    expected = {
        "receipt_date": "2026-01-01",
        "reporter_type": 1,
        "patient_age": 0,
        "events": [
            {
                "term": "Headache (mild)",
                "serious": False,
                "onset_date": None,
            }
        ],
    }

    extraction = {
        "fields": {
            "receipt_date": wrapped("2026-01-01"),
            "reporter_type": {
                "value": 1,
                "label": "Physician",
                "confidence": "High",
            },
            "patient_age": wrapped(0),
            "events": [
                {
                    "term": wrapped("Headache (mild)"),
                    "serious": wrapped(False),
                    "onset_date": wrapped(None),
                }
            ],
        }
    }

    result = score_report(expected, extraction)

    assert result["counts"]["correct"] == 5
    assert result["counts"]["paired_absent"] == 1
    assert result["counts"]["wrong"] == 0
    assert result["counts"]["missing"] == 0
    assert result["counts"]["extra"] == 0
    assert result["score"] == 1.0


def test_events_are_matched_by_term_not_position():
    expected = {
        "receipt_date": "2026-01-01",
        "reporter_type": 1,
        "patient_age": 50,
        "events": [
            {"term": "Headache", "serious": False, "onset_date": None},
            {"term": "Nausea", "serious": True, "onset_date": None},
        ],
    }

    extraction = {
        "fields": {
            "receipt_date": wrapped("2026-01-01"),
            "reporter_type": {"value": 1, "confidence": "High"},
            "patient_age": wrapped(50),
            "events": [
                {
                    "term": wrapped("Nausea"),
                    "serious": wrapped(True),
                    "onset_date": wrapped(None),
                },
                {
                    "term": wrapped("Headache"),
                    "serious": wrapped(False),
                    "onset_date": wrapped(None),
                },
            ],
        }
    }

    result = score_report(expected, extraction)

    assert result["counts"]["correct"] == 7
    assert result["counts"]["wrong"] == 0
    assert result["counts"]["missing"] == 0
    assert result["counts"]["extra"] == 0
    assert result["score"] == 1.0


def test_missing_wrong_extra_and_high_confidence_issue():
    expected = {
        "receipt_date": "2026-01-01",
        "reporter_type": 1,
        "patient_age": None,
        "events": [],
    }

    extraction = {
        "fields": {
            "receipt_date": wrapped("2026-01-02"),
            "reporter_type": {"value": None, "confidence": "Low"},
            "patient_age": wrapped(45, "High"),
            "events": [],
        }
    }

    result = score_report(expected, extraction)

    assert result["counts"]["wrong"] == 1
    assert result["counts"]["missing"] == 1
    assert result["counts"]["extra"] == 1

    high_confidence_fields = {
        issue["field"]
        for issue in result["high_confidence_issues"]
    }

    assert high_confidence_fields == {
        "receipt_date",
        "patient_age",
    }


def test_high_confidence_wrong_event_date_and_missing_seriousness():
    expected = {
        "receipt_date": "2026-01-01",
        "reporter_type": 1,
        "patient_age": 0,
        "events": [
            {
                "term": "Hepatic enzyme increased",
                "serious": True,
                "onset_date": "2026-02-03",
            }
        ],
    }

    extraction = {
        "fields": {
            "receipt_date": wrapped("2026-01-01"),
            "reporter_type": wrapped(1),
            "patient_age": wrapped(8, "High"),
            "events": [
                {
                    "term": wrapped("Hepatic enzyme increased"),
                    "serious": wrapped(None, "High"),
                    "onset_date": wrapped("2026-03-02", "High"),
                }
            ],
        }
    }

    result = score_report(expected, extraction)

    assert result["counts"]["correct"] == 3
    assert result["counts"]["wrong"] == 2
    assert result["counts"]["missing"] == 1
    assert result["counts"]["extra"] == 0

    assert result["per_field"]["patient_age"]["counts"]["wrong"] == 1
    assert result["per_field"]["serious"]["counts"]["missing"] == 1
    assert result["per_field"]["onset_date"]["counts"]["wrong"] == 1

    high_confidence_fields = {
        issue["field"]
        for issue in result["high_confidence_issues"]
    }

    assert high_confidence_fields == {
        "patient_age",
        "events[Hepatic enzyme increased].onset_date",
    }


def test_boolean_false_is_not_equal_to_integer_zero():
    expected = {
        "receipt_date": "2026-01-01",
        "reporter_type": 1,
        "patient_age": 0,
        "events": [
            {
                "term": "Headache",
                "serious": False,
                "onset_date": None,
            }
        ],
    }

    extraction = {
        "fields": {
            "receipt_date": wrapped("2026-01-01"),
            "reporter_type": wrapped(1),
            "patient_age": wrapped(0),
            "events": [
                {
                    "term": wrapped("Headache"),
                    "serious": wrapped(0),
                    "onset_date": wrapped(None),
                }
            ],
        }
    }

    result = score_report(expected, extraction)

    assert result["counts"]["wrong"] == 1
    assert result["per_field"]["serious"]["counts"]["wrong"] == 1
