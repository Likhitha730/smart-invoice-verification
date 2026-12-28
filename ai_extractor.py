import json
import re
import urllib.request

SYSTEM_PROMPT = """You extract data from supplier invoices. Return ONLY valid JSON with keys:
vendor, invoice_number, invoice_date, due_date, currency, subtotal, tax, total, line_items.
line_items must be a list of objects with description, quantity, unit_price, amount.
Use null for unknown scalar values, [] for unknown line items. Do not guess. Amounts must be numbers."""

def extract_invoice_with_ollama(text: str, model: str = "llama3.2"):
    payload = {"model": model, "stream": False, "format": "json",
               "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": "Invoice text:\n" + text[:18000]}]}
    req = urllib.request.Request("http://localhost:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
        content = result.get("message", {}).get("content", "{}")
        data = json.loads(content)
        return normalize(data), None
    except Exception as e:
        return fallback_extract(text), f"Ollama extraction failed ({e}). Basic extraction was used instead; verify every field."

def normalize(data):
    keys = ["vendor", "invoice_number", "invoice_date", "due_date", "currency", "subtotal", "tax", "total", "line_items"]
    out = {k: data.get(k) for k in keys}
    for k in ["subtotal", "tax", "total"]:
        try: out[k] = float(out[k]) if out[k] is not None else 0.0
        except (ValueError, TypeError): out[k] = 0.0
    out["line_items"] = out.get("line_items") or []
    if not isinstance(out["line_items"], list): out["line_items"] = []
    return out

def fallback_extract(text):
    def find(pattern):
        m = re.search(pattern, text, re.I | re.M)
        return m.group(1).strip() if m else ""
    vendor = ""
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    if lines: vendor = lines[0][:100]
    number = find(r"(?:invoice\s*(?:no|number|#)\s*[:#-]?\s*)([A-Z0-9][A-Z0-9/_-]+)")
    date = find(r"(?:invoice\s*date|date)\s*[:#-]?\s*([0-9]{1,4}[-/.][0-9]{1,2}[-/.][0-9]{1,4})")
    due = find(r"(?:due\s*date)\s*[:#-]?\s*([0-9]{1,4}[-/.][0-9]{1,2}[-/.][0-9]{1,4})")
    def amount(pattern):
        value = find(pattern)
        try: return float(value.replace(",", "").replace("₹", "").replace("$", "").strip())
        except: return 0.0
    total = amount(r"(?:grand\s*total|total\s*due|total)\s*[:₹$ ]+\s*([0-9,]+(?:\.[0-9]{1,2})?)")
    subtotal = amount(r"(?:sub\s*total|subtotal)\s*[:₹$ ]+\s*([0-9,]+(?:\.[0-9]{1,2})?)")
    tax = amount(r"(?:tax|gst|vat)\s*[:₹$ ]+\s*([0-9,]+(?:\.[0-9]{1,2})?)")
    currency = "INR" if "₹" in text or "INR" in text.upper() else "USD" if "$" in text else ""
    return {"vendor": vendor, "invoice_number": number, "invoice_date": date, "due_date": due,
            "currency": currency, "subtotal": subtotal, "tax": tax, "total": total, "line_items": []}
