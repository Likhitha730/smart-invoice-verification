import json
import streamlit as st
import pandas as pd
from pathlib import Path
from extractor import extract_invoice_text
from ai_extractor import extract_invoice_with_ollama, fallback_extract
from validator import validate_invoice
from database import init_db, find_duplicate, save_invoice, list_invoices

st.set_page_config(page_title="Smart Invoice Verification", page_icon="🧾", layout="wide")
init_db()

st.title("🧾 Smart Invoice Verification")
st.caption("Extract invoice data, check arithmetic and duplicates, and route uncertain cases to a human. This tool never approves or pays invoices.")

with st.sidebar:
    st.header("Settings")
    use_ollama = st.toggle("Use local Ollama AI", value=False, help="Optional. The app works without Ollama using basic text extraction.")
    model = st.text_input("Ollama model", value="llama3.2")
    st.caption("For Ollama: run `ollama pull llama3.2` and keep `ollama serve` running.")
    st.divider()
    st.subheader("Previously processed")
    history = list_invoices()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
    else:
        st.info("No invoices saved yet.")

uploaded = st.file_uploader("Upload an invoice (PDF, PNG, JPG, JPEG)", type=["pdf", "png", "jpg", "jpeg"])
if uploaded:
    raw = uploaded.getvalue()
    st.subheader("1. Source document")
    st.write(f"**File:** {uploaded.name} · **Size:** {len(raw):,} bytes")
    with st.expander("Preview extracted source text"):
        text, extraction_notes = extract_invoice_text(uploaded.name, raw)
        st.text(text[:12000] if text else "No text could be extracted.")
        for note in extraction_notes:
            st.warning(note)

    if not text.strip():
        st.error("No readable text was found. Try a clearer scan or enter the invoice details manually below.")
        text = ""

    st.subheader("2. Extract invoice fields")
    if "invoice_data" not in st.session_state or st.session_state.get("last_upload") != uploaded.name:
        if use_ollama and text.strip():
            with st.spinner("Extracting fields with local Ollama..."):
                data, ai_note = extract_invoice_with_ollama(text, model)
            if ai_note:
                st.warning(ai_note)
        else:
            data = fallback_extract(text)
        st.session_state.invoice_data = data
        st.session_state.last_upload = uploaded.name

    data = st.session_state.invoice_data
    with st.form("invoice_review"):
        c1, c2, c3 = st.columns(3)
        with c1:
            vendor = st.text_input("Vendor", value=str(data.get("vendor") or ""))
            invoice_number = st.text_input("Invoice number", value=str(data.get("invoice_number") or ""))
        with c2:
            invoice_date = st.text_input("Invoice date (YYYY-MM-DD)", value=str(data.get("invoice_date") or ""))
            due_date = st.text_input("Due date (YYYY-MM-DD)", value=str(data.get("due_date") or ""))
        with c3:
            currency = st.text_input("Currency", value=str(data.get("currency") or "INR"))
            total = st.number_input("Grand total", min_value=0.0, value=float(data.get("total") or 0), step=0.01, format="%.2f")
        subtotal = st.number_input("Subtotal", min_value=0.0, value=float(data.get("subtotal") or 0), step=0.01, format="%.2f")
        tax = st.number_input("Tax", min_value=0.0, value=float(data.get("tax") or 0), step=0.01, format="%.2f")
        st.markdown("**Line items** (edit the JSON if needed)")
        line_items_text = st.text_area("Line items JSON", value=json.dumps(data.get("line_items") or [], indent=2), height=180)
        submitted = st.form_submit_button("Verify invoice", type="primary")

    if submitted:
        try:
            line_items = json.loads(line_items_text)
            if not isinstance(line_items, list):
                raise ValueError("Line items must be a JSON list.")
        except Exception as e:
            st.error(f"Invalid line items JSON: {e}")
            st.stop()

        invoice = {
            "vendor": vendor.strip(), "invoice_number": invoice_number.strip(),
            "invoice_date": invoice_date.strip(), "due_date": due_date.strip(),
            "currency": currency.strip().upper() or "INR",
            "subtotal": round(subtotal, 2), "tax": round(tax, 2),
            "total": round(total, 2), "line_items": line_items,
            "source_file": uploaded.name
        }
        duplicate = find_duplicate(invoice["vendor"], invoice["invoice_number"])
        checks = validate_invoice(invoice, duplicate)
        st.session_state.verified_invoice = invoice
        st.session_state.verified_checks = checks
        st.session_state.verified_duplicate = duplicate

if "verified_invoice" in st.session_state and st.session_state.get("last_upload") == uploaded.name if uploaded else False:
    invoice = st.session_state.verified_invoice
    checks = st.session_state.verified_checks
    duplicate = st.session_state.verified_duplicate
    st.subheader("3. Verification result")
    needs_review = any(x["status"] == "REVIEW" for x in checks)
    if needs_review:
        st.error("HUMAN REVIEW REQUIRED — do not approve based only on this extraction.")
    else:
        st.success("No issues detected by the prototype checks. A clerk must still verify the source document.")
    for item in checks:
        (st.error if item["status"] == "REVIEW" else st.warning if item["status"] == "WARNING" else st.success)(f'{item["status"]}: {item["message"]}')
    if duplicate:
        st.warning(f'Possible duplicate: an existing record has this vendor and invoice number (record #{duplicate["id"]}).')
    if st.button("Save reviewed invoice to local history"):
        record_id = save_invoice(invoice, "HUMAN_REVIEW" if needs_review else "CHECKS_PASSED")
        st.success(f"Saved locally as record #{record_id}. This is not a payment approval.")
        st.rerun()
    st.download_button("Download verification JSON", data=json.dumps({"invoice": invoice, "checks": checks, "possible_duplicate": duplicate}, indent=2), file_name="invoice_verification.json", mime="application/json")

st.divider()
st.caption("Prototype limitations: extraction can be imperfect; OCR is optional and requires Tesseract; duplicate matching is exact on normalized vendor + invoice number; no accounting-system integration.")
