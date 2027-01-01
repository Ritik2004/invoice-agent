import sqlite3
import json
from typing import List
from app.schemas import InvoiceSchema
from app.extract import extract_invoice_details
from pathlib import Path
DB_PATH = "data/invoices.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices(
         id INTEGER PRIMARY KEY,
         invoice_number TEXT,
         vendor_name TEXT,
         vendor_email TEXT,
         customer_name TEXT,
         currency TEXT,
         category TEXT,
         issue_date TEXT,
         due_date TEXT,
         subtotal REAL,
         tax REAL,
         total REAL,
         line_items TEXT,
         paid INTEGER DEFAULT 0,
         UNIQUE(invoice_number, vendor_name)        
        )
    """)
    conn.commit()
    conn.close()

def save_invoice(invoice:InvoiceSchema)->None:
    data = invoice.model_dump()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT OR IGNORE INTO invoices(
            invoice_number,
            vendor_name,
            vendor_email,
            customer_name,
            currency,
            category,
            issue_date,
            due_date,
            subtotal,
            tax,
            total,
            line_items
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        data["invoice_number"],
        data["vendor_name"],
        data["vendor_email"],
        data["customer_name"],
        data["currency"],
        data["category"],
        str(data["issue_date"]),
        str(data["due_date"]) if data["due_date"] else None,
        data["subtotal"],
        data["tax"],
        data["total"],
        json.dumps(data["line_items"])
    ))
    conn.commit()
    conn.close()

def get_overdue_invoices(today:str)->List:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("""
     SELECT vendor_name,invoice_number,total,due_date,currency FROM invoices WHERE
     due_date<? AND paid=0 
   """, (today,))
    overdue_invoices = cursor.fetchall()
    conn.close()
    return overdue_invoices

def get_total_spend(category:str, start_date:str,end_date:str)->list:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("""
     SELECT currency, SUM(total)
     FROM invoices
     WHERE category =? AND issue_Date>= ? AND issue_date<= ?
     GROUP BY currency
   """,(category,start_date,end_date))
    total_spend = cursor.fetchall()
    conn.close()
    return total_spend

def get_invoice(invoice_number:str)->tuple | None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("""
       SELECT vendor_name, vendor_email, invoice_number, total,currency,due_date
       FROM invoices 
       WHERE invoice_number =? 
  """,(invoice_number,))
    total_invocie = cursor.fetchone()
    conn.close()
    return total_invocie
     

if __name__ == "__main__":
    init_db()
    # print(get_overdue_invoices("2026-12-23"))
    print(get_total_spend("software", "2026-10-01", "2026-12-31"))
    print(get_total_spend("travel",   "2026-12-01", "2026-12-31"))
    print(get_invoice("AH-2026-1104"))
print(get_invoice("FAKE-1"))
    # for pdf in Path("data/samples").glob("*.pdf"):
    #     try:
    #         invoice = extract_invoice_details(str(pdf))
    #         save_invoice(invoice)
    #     except Exception as e:
    #         print("Error extracting details from invoice:",pdf,e)