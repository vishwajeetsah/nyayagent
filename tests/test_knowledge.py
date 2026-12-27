from nyayagent.knowledge import document_checklist


def test_document_checklist_returns_a_copy():
    docs = document_checklist("labour")
    docs.append("citizen-specific note")
    assert "citizen-specific note" not in document_checklist("labour")


def test_document_checklist_unknown_category_falls_back():
    assert document_checklist("unknown") == document_checklist("general_civil")
