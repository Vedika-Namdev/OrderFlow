# OrderFlow – Inventory & Order Management System

A production-style backend REST API built with **FastAPI**, **SQLAlchemy**, **Pydantic**, **JWT Authentication**, and **Pytest**. Designed to handle product catalogs, inventory tracking, atomic order processing, and sales reporting.

## Key Features
- **Authentication & RBAC:** User registration/login using **JWT** and **bcrypt** password hashing with `admin`, `manager`, and `customer` roles.
- **Category & Product Management:** Full CRUD APIs with search, filtering, sorting, and pagination.
- **Low-Stock Alerts:** Dedicated endpoint to flag products at or below `low_stock_threshold`.
- **Atomic Order Processing:** Database transactions (`flush`, `commit`, `rollback`) ensure stock is deducted accurately and restored on cancellation.
- **Sales Reporting:** Aggregated summary of active orders, cancelled orders, and total revenue.
- **Rate Limiting:** API protection using `slowapi` (e.g., 10 requests/minute on root endpoint).
- **Automated Testing:** Integration tests built with `pytest` and FastAPI `TestClient`.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **Database / ORM:** SQLite (compatible with SQL Server / PostgreSQL), SQLAlchemy
- **Validation:** Pydantic v2
- **Security:** JWT (`python-jose`), `passlib[bcrypt]`, `slowapi`
- **Testing:** Pytest, HTTPX

## Setup & Installation
```powershell
# 1. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python -m uvicorn app.main:app --reload