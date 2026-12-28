import sqlite3, json
from pathlib import Path
DB_PATH = Path(__file__).parent / "data" / "invoices.db"

def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT, vendor TEXT, invoice_number TEXT,
            invoice_date TEXT, due_date TEXT, currency TEXT, subtotal REAL, tax REAL,
            total REAL, status TEXT, source_file TEXT, payload TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def norm(s):
    return " ".join((s or "").strip().lower().split())

def find_duplicate(vendor, invoice_number):
    if not vendor or not invoice_number: return None
    with connect() as conn:
        row = conn.execute("SELECT id, vendor, invoice_number, created_at FROM invoices").fetchall()
    for r in row:
        if norm(r["vendor"]) == norm(vendor) and norm(r["invoice_number"]) == norm(invoice_number):
            return dict(r)
    return None

def save_invoice(inv, status):
    with connect() as conn:
        cur = conn.execute("""INSERT INTO invoices
            (vendor, invoice_number, invoice_date, due_date, currency, subtotal, tax, total, status, source_file, payload)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (inv.get("vendor"), inv.get("invoice_number"), inv.get("invoice_date"), inv.get("due_date"),
             inv.get("currency"), inv.get("subtotal"), inv.get("tax"), inv.get("total"), status,
             inv.get("source_file"), json.dumps(inv)))
        return cur.lastrowid

def list_invoices():
    with connect() as conn:
        rows = conn.execute("SELECT id, vendor, invoice_number, total, currency, status, created_at FROM invoices ORDER BY id DESC LIMIT 30").fetchall()
    return [dict(r) for r in rows]
