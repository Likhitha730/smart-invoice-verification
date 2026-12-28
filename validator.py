from datetime import datetime

def validate_invoice(invoice, duplicate=None):
    checks = []
    def add(status, message): checks.append({"status": status, "message": message})
    for field, label in [("vendor", "Vendor"), ("invoice_number", "Invoice number"), ("invoice_date", "Invoice date"), ("total", "Grand total")]:
        value = invoice.get(field)
        if value in (None, "", 0):
            add("REVIEW", f"{label} is missing or zero.")
        else:
            add("PASS", f"{label} is present.")
    if duplicate:
        add("REVIEW", "Possible duplicate: vendor and invoice number match a previously saved invoice.")
    else:
        add("PASS", "No exact vendor + invoice-number duplicate found in local history.")

    subtotal, tax, total = float(invoice.get("subtotal") or 0), float(invoice.get("tax") or 0), float(invoice.get("total") or 0)
    if subtotal or tax:
        expected = round(subtotal + tax, 2)
        if abs(expected - total) > 0.02:
            add("REVIEW", f"Subtotal + tax ({expected:.2f}) does not match grand total ({total:.2f}).")
        else:
            add("PASS", "Subtotal + tax matches grand total.")
    else:
        add("WARNING", "Subtotal/tax not available; total arithmetic could not be checked.")

    items = invoice.get("line_items") or []
    if items:
        sum_items = 0.0
        item_problem = False
        for item in items:
            try:
                qty = float(item.get("quantity", 0))
                price = float(item.get("unit_price", 0))
                amount = float(item.get("amount", 0))
                if qty and price and abs(qty * price - amount) > 0.02: item_problem = True
                sum_items += amount
            except Exception:
                item_problem = True
        if item_problem:
            add("REVIEW", "One or more line items have missing or inconsistent quantity/price/amount values.")
        elif subtotal and abs(sum_items - subtotal) > 0.02:
            add("REVIEW", f"Line item amounts ({sum_items:.2f}) do not match subtotal ({subtotal:.2f}).")
        else:
            add("PASS", "Line items passed available arithmetic checks.")
    else:
        add("WARNING", "No line items were extracted; clerk should compare them with the source.")

    inv_date, due_date = invoice.get("invoice_date"), invoice.get("due_date")
    if inv_date and due_date:
        try:
            a = datetime.fromisoformat(inv_date)
            b = datetime.fromisoformat(due_date)
            if b < a: add("WARNING", "Due date is earlier than invoice date; confirm the dates.")
            else: add("PASS", "Due date is not earlier than invoice date.")
        except ValueError:
            add("WARNING", "Date format could not be validated. Use YYYY-MM-DD for reliable checking.")
    return checks
