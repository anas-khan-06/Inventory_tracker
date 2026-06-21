# InvenTrack — Django Inventory Management System

A full-featured inventory management system built with Django 5.2 and PostgreSQL.

## Run & Operate

- **Start the app:** workflow `Inventory Management (Django)` — runs on port 8000
- **Default login:** `admin` / `admin123`
- **Admin panel:** `/inventory/admin/`
- **Migrations:** `cd artifacts/inventory && python manage.py makemigrations && python manage.py migrate`

## Stack

- Python 3.11 + Django 5.2
- PostgreSQL (Replit managed) via psycopg2
- WhiteNoise for static file serving
- Bootstrap 5.3 UI with sidebar layout

## Where things live

- `artifacts/inventory/` — Django project root
- `artifacts/inventory/inventory_project/` — Django settings, URLs, WSGI
- `artifacts/inventory/inventory/` — Main app (models, views, forms, URLs, admin)
- `artifacts/inventory/inventory/templates/` — HTML templates
- `artifacts/inventory/start.sh` — Startup script (migrate → seed → serve)

## Product

**Inventory Management System** with:
- **Dashboard** — real-time stats: total products, low stock alerts, stock value, recent movements
- **Products** — full CRUD with SKU, category, supplier, pricing, stock level, images
- **Categories** — organize products into categories
- **Suppliers** — manage supplier contacts and view their products/orders
- **Stock Movements** — record stock in/out/adjustments/returns with reference tracking
- **Purchase Orders** — create orders with line items, track status (Draft → Ordered → Received)
- **Low Stock Report** — see all products at or below reorder level
- **Django Admin** — full admin panel at `/inventory/admin/`

## Data Models

- `Category` — product categories
- `Supplier` — supplier contact info
- `Product` — SKU, pricing, quantity, reorder level, category, supplier
- `StockMovement` — tracks every inventory change (auto-updates product quantity)
- `PurchaseOrder` + `PurchaseOrderItem` — procurement management

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- Always run `makemigrations` after changing models before restarting
- The start.sh auto-seeds sample data on first run
- Static files served by WhiteNoise (no separate static server needed)

## Pointers

- See the `pnpm-workspace` skill for workspace structure details
