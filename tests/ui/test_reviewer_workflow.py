from pathlib import Path


def test_reviewer_can_create_edit_delete_and_reload_case(
    page, base_url, reviewer_client
):
    # 1. Open the application as Reviewer
    page.goto(base_url)

    page.locator("#role").select_option("reviewer-token-7f3a")

    # 2. Load the supplied report
    report_text = Path("documents/doc-01.txt").read_text()
    page.locator("#report-text").fill(report_text)

    # 3. Extract and create the case
    page.locator("#extract-btn").click()
    page.locator("#extract-result").wait_for(state="visible")
    
    
    page.locator("#create-btn").wait_for(state="visible")
    assert page.locator("#create-btn").is_enabled()
    page.locator("#create-btn").click()

    page.locator("#case-id").wait_for(state="visible")
    case_id = page.locator("#case-id").inner_text()

    # 4. Independently read the newly created case through the API
    initial_response = reviewer_client.get(f"/cases/{case_id}")
    assert initial_response.status_code == 200

    initial_case = initial_response.json()
    assert initial_case["patient_age"] == 54
    assert len(initial_case["events"]) == 2

    surviving_event = initial_case["events"][0]
    deleted_event = initial_case["events"][1]

    # 5. Edit the scalar field
    page.locator("#patient_age").fill("55")

    # 6. Delete one existing event using its stored record ID
    deleted_row = page.locator(
        f'#events tbody tr[data-record-id="{deleted_event["record_id"]}"]'
    )
    deleted_row.get_by_role("button", name="Delete").click()

    # 7. Add a new event
    page.locator("#add-event").click()

    new_row = page.locator("#events tbody tr").last
    new_row.locator('[aria-label="Reported Term"]').fill(
        "Follow-up dizziness"
    )
    new_row.locator('[aria-label="Serious"]').check()
    new_row.locator('[aria-label="Onset Date"]').fill("2026-03-12")

    # 8. Save the changes
    page.locator("#save-btn").click()
    page.get_by_text("Saved.").wait_for()

    # 9. Verify persistence independently through the API
    saved_response = reviewer_client.get(f"/cases/{case_id}")
    assert saved_response.status_code == 200

    saved_case = saved_response.json()

    assert saved_case["patient_age"] == 55

    saved_record_ids = {
        event["record_id"] for event in saved_case["events"]
    }

    assert surviving_event["record_id"] in saved_record_ids
    assert deleted_event["record_id"] not in saved_record_ids

    assert any(
        event["term"] == "Follow-up dizziness"
        and event["serious"] is True
        for event in saved_case["events"]
    )

    # 10. Reload the browser and reopen the same case
    page.reload()

    case_row = page.locator(
        f'#case-list tbody tr[data-case-id="{case_id}"]'
    )

    case_row.wait_for(state="visible")
    case_row.click()

    page.locator("#editor").wait_for(state="visible")

    

    reloaded_terms = [
        row.locator('[aria-label="Reported Term"]').input_value()
        for row in page.locator("#events tbody tr").all()
    ]

    assert surviving_event["term"] in reloaded_terms
    assert "Follow-up dizziness" in reloaded_terms
    assert deleted_event["term"] not in reloaded_terms
