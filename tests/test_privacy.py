from app.services.privacy import build_audit_event, compliance_score, redact_phi


def test_redact_phi_masks_common_identifiers():
    text = "Patient ID: ABCD-12345, email jane@example.com, phone 415-555-0198, DOB 04/18/1978"
    redacted, counts = redact_phi(text)
    assert "jane@example.com" not in redacted
    assert "415-555-0198" not in redacted
    assert "04/18/1978" not in redacted
    assert counts["EMAIL"] == 1
    assert counts["PHONE"] == 1
    assert counts["DATE"] == 1


def test_audit_event_uses_hashed_document_reference():
    event = build_audit_event("document_analysis", "note.pdf", "patient text")
    assert event["action"] == "document_analysis"
    assert event["document_ref"] != "note.pdf"
    assert len(event["document_ref"]) == 16


def test_compliance_score_counts_privacy_mode_controls():
    score = compliance_score({"EMAIL": 1}, privacy_mode=True)
    assert score["enabled_controls"] >= 5
    assert score["phi_findings"] == 1
