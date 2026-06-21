#!/bin/bash
set -e

cd "$(dirname "$0")"

export DJANGO_SETTINGS_MODULE=inventory_project.settings

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput 2>/dev/null || true

echo "Creating superuser if not exists..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin / admin123')
else:
    print('Superuser already exists')
"

echo "Loading sample data..."
python manage.py shell -c "
from inventory.models import Category, Supplier, Product, StockMovement
if Category.objects.count() == 0:
    cats = ['Electronics', 'Office Supplies', 'Furniture', 'Clothing', 'Food & Beverages']
    cat_objs = [Category.objects.create(name=c, description=f'{c} category') for c in cats]

    s1 = Supplier.objects.create(name='Tech Distributors Inc.', contact_person='Alice Johnson', email='alice@techdist.com', phone='+1 555-0100')
    s2 = Supplier.objects.create(name='Office Depot Wholesale', contact_person='Bob Smith', email='bob@officedepot.com', phone='+1 555-0200')
    s3 = Supplier.objects.create(name='Global Furnishings Ltd.', contact_person='Carol Davis', email='carol@globalfurn.com', phone='+1 555-0300')

    products = [
        {'name': 'MacBook Pro 14\"', 'sku': 'TECH-001', 'category': cat_objs[0], 'supplier': s1, 'unit_price': 1999.99, 'cost_price': 1600.00, 'quantity': 25, 'reorder_level': 5},
        {'name': 'iPhone 15 Pro', 'sku': 'TECH-002', 'category': cat_objs[0], 'supplier': s1, 'unit_price': 999.99, 'cost_price': 750.00, 'quantity': 50, 'reorder_level': 10},
        {'name': 'Wireless Keyboard', 'sku': 'TECH-003', 'category': cat_objs[0], 'supplier': s1, 'unit_price': 89.99, 'cost_price': 45.00, 'quantity': 3, 'reorder_level': 15},
        {'name': 'A4 Paper Ream', 'sku': 'OFF-001', 'category': cat_objs[1], 'supplier': s2, 'unit_price': 12.99, 'cost_price': 7.00, 'quantity': 200, 'reorder_level': 50},
        {'name': 'Ballpoint Pens (Box)', 'sku': 'OFF-002', 'category': cat_objs[1], 'supplier': s2, 'unit_price': 8.49, 'cost_price': 3.50, 'quantity': 8, 'reorder_level': 20},
        {'name': 'Standing Desk', 'sku': 'FURN-001', 'category': cat_objs[2], 'supplier': s3, 'unit_price': 599.99, 'cost_price': 350.00, 'quantity': 0, 'reorder_level': 3},
        {'name': 'Ergonomic Chair', 'sku': 'FURN-002', 'category': cat_objs[2], 'supplier': s3, 'unit_price': 449.99, 'cost_price': 280.00, 'quantity': 12, 'reorder_level': 4},
        {'name': 'USB-C Hub', 'sku': 'TECH-004', 'category': cat_objs[0], 'supplier': s1, 'unit_price': 49.99, 'cost_price': 22.00, 'quantity': 2, 'reorder_level': 10},
    ]
    created = []
    for p in products:
        obj = Product(**p)
        obj.save()
        created.append(obj)

    StockMovement.objects.create(product=created[0], movement_type='IN', quantity=25, reference='PO-INIT', notes='Initial stock')
    StockMovement.objects.create(product=created[1], movement_type='IN', quantity=50, reference='PO-INIT', notes='Initial stock')
    StockMovement.objects.create(product=created[3], movement_type='IN', quantity=200, reference='PO-INIT', notes='Initial stock')
    print('Sample data loaded.')
else:
    print('Data already exists, skipping seed.')
"

PORT="${PORT:-8000}"
echo "Starting Django server on port $PORT..."
exec python manage.py runserver "0.0.0.0:$PORT"
