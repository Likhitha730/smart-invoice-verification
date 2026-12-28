from validator import validate_invoice

def test_total_mismatch_is_review():
    inv = {"vendor":"A", "invoice_number":"1", "invoice_date":"2026-01-01",
           "due_date":"2026-02-01", "subtotal":100, "tax":18, "total":120,
           "line_items":[]}
    checks = validate_invoice(inv)
    assert any(c["status"] == "REVIEW" and "does not match" in c["message"] for c in checks)

def test_missing_number_is_review():
    inv = {"vendor":"A", "invoice_number":"", "invoice_date":"2026-01-01",
           "subtotal":100, "tax":0, "total":100, "line_items":[]}
    checks = validate_invoice(inv)
    assert any(c["status"] == "REVIEW" and "Invoice number" in c["message"] for c in checks)
