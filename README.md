# Pulse

A lightweight business management platform built from scratch with Flask —
treats your customers, stock, and cash flow as live signals on one dashboard.
Covers the three core modules of a small-business ERP system:

- **CRM** — track customers and leads, with status (Lead / Active / Inactive)
- **Inventory** — products with SKUs, stock levels, reorder thresholds, and a
  full stock movement/audit log
- **Invoicing** — create invoices with line items pulled from the product
  catalog, track status (Draft / Sent / Paid / Overdue), and auto-deduct
  stock when an invoice is sent

## Tech stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login
- **Database:** SQLite (swap the `SQLALCHEMY_DATABASE_URI` for Postgres/MySQL
  in production)
- **Frontend:** Server-rendered Jinja2 templates, hand-written CSS (no
  framework), Chart.js for live dashboard charts — deep-space palette with a
  violet-to-cyan gradient signature and an animated pulse motif

## Project structure

```
sachin-erp/
├── app/
│   ├── __init__.py        # app factory
│   ├── models.py          # SQLAlchemy models
│   ├── blueprints/        # auth, dashboard, customers, products, invoices, inventory
│   ├── templates/
│   └── static/css/
├── run.py
└── requirements.txt
```

## Running locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Then visit `http://localhost:5000`, register an account, and start adding
customers, products, and invoices.

## Notes

This is a from-scratch implementation built for learning/portfolio purposes —
it is not affiliated with or derived from any existing ERP product.
