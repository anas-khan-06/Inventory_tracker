@echo off
title InvenTrack — Setup
color 0A
cls

echo ============================================================
echo   InvenTrack - Inventory Management System
echo   One-Time Setup Script for Windows
echo ============================================================
echo.

:: ── Step 1: Check Python ────────────────────────────────────
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ERROR: Python is not installed or not in PATH.
    echo  Please download Python from https://python.org and install it.
    echo  Make sure to tick "Add Python to PATH" during install.
    echo.
    pause
    exit /b 1
)
python --version
echo        OK!
echo.

:: ── Step 2: Install packages ────────────────────────────────
echo [2/6] Installing required packages...
echo        This may take a minute...
echo.
pip install django python-decouple pillow whitenoise pymysql --quiet --disable-pip-version-check
if errorlevel 1 (
    echo  ERROR: Failed to install packages.
    echo  Try running this script as Administrator.
    pause
    exit /b 1
)
echo        Packages installed successfully!
echo.

:: ── Step 3: Ask for MySQL credentials ───────────────────────
echo [3/6] MySQL Database Setup
echo.
echo        Enter your MySQL credentials below.
echo        (Press ENTER to accept the default shown in brackets)
echo.
set /p DB_NAME="        Database name [inventory_db]: "
if "%DB_NAME%"=="" set DB_NAME=inventory_db

set /p DB_USER="        MySQL username [root]: "
if "%DB_USER%"=="" set DB_USER=root

set /p DB_PASSWORD="        MySQL password: "

set /p DB_HOST="        MySQL host [127.0.0.1]: "
if "%DB_HOST%"=="" set DB_HOST=127.0.0.1

set /p DB_PORT="        MySQL port [3306]: "
if "%DB_PORT%"=="" set DB_PORT=3306

echo.

:: ── Step 4: Create the .env file ────────────────────────────
echo [4/6] Creating .env configuration file...
(
    echo SECRET_KEY=django-inventory-secret-key-change-in-production
    echo DB_ENGINE=mysql
    echo DB_NAME=%DB_NAME%
    echo DB_USER=%DB_USER%
    echo DB_PASSWORD=%DB_PASSWORD%
    echo DB_HOST=%DB_HOST%
    echo DB_PORT=%DB_PORT%
) > .env
echo        .env file created!
echo.

:: ── Step 5: Create MySQL database ───────────────────────────
echo [5/6] Creating MySQL database "%DB_NAME%"...
mysql -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% -e "CREATE DATABASE IF NOT EXISTS %DB_NAME% CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>nul
if errorlevel 1 (
    echo.
    echo  WARNING: Could not create database automatically.
    echo  Please open MySQL Workbench or MySQL Shell and run:
    echo.
    echo      CREATE DATABASE %DB_NAME% CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
    echo.
    echo  Then press any key to continue...
    pause >nul
) else (
    echo        Database "%DB_NAME%" is ready!
)
echo.

:: ── Step 6: Run migrations ───────────────────────────────────
echo [6/6] Setting up database tables...
python manage.py migrate --noinput
if errorlevel 1 (
    echo.
    echo  ERROR: Migration failed. Check your MySQL credentials in .env
    echo  and make sure the database "%DB_NAME%" exists.
    echo.
    pause
    exit /b 1
)
echo.

:: ── Create default admin account ────────────────────────────
echo        Creating default admin account...
python manage.py shell -c "from django.contrib.auth import get_user_model; U=get_user_model(); U.objects.filter(username='admin').exists() or U.objects.create_superuser('admin','admin@example.com','admin123')" 2>nul

:: ── Load sample data ─────────────────────────────────────────
echo        Loading sample inventory data...
python manage.py shell -c "
from inventory.models import Category, Supplier, Product, StockMovement
if Category.objects.count() == 0:
    cats = [Category.objects.create(name=c, description=c+' category') for c in ['Electronics','Office Supplies','Furniture','Clothing']]
    s1 = Supplier.objects.create(name='Tech Distributors Inc.', contact_person='Alice Johnson', email='alice@techdist.com', phone='+1 555-0100')
    s2 = Supplier.objects.create(name='Office Depot Wholesale', contact_person='Bob Smith', email='bob@officedepot.com', phone='+1 555-0200')
    products = [
        dict(name='MacBook Pro 14',sku='TECH-001',category=cats[0],supplier=s1,unit_price=1999.99,cost_price=1600,quantity=25,reorder_level=5),
        dict(name='iPhone 15 Pro',sku='TECH-002',category=cats[0],supplier=s1,unit_price=999.99,cost_price=750,quantity=50,reorder_level=10),
        dict(name='Wireless Keyboard',sku='TECH-003',category=cats[0],supplier=s1,unit_price=89.99,cost_price=45,quantity=3,reorder_level=15),
        dict(name='A4 Paper Ream',sku='OFF-001',category=cats[1],supplier=s2,unit_price=12.99,cost_price=7,quantity=200,reorder_level=50),
        dict(name='Ergonomic Chair',sku='FURN-001',category=cats[2],supplier=s2,unit_price=449.99,cost_price=280,quantity=0,reorder_level=3),
    ]
    for p in products:
        Product.objects.create(**p)
    print('Sample data loaded.')
else:
    print('Data already exists.')
" 2>nul

echo.
echo ============================================================
echo   Setup Complete!
echo ============================================================
echo.
echo   Login at:  http://127.0.0.1:8000/inventory/
echo   Username:  admin
echo   Password:  admin123
echo.
echo   Starting the server now...
echo   (Close this window to stop the server)
echo.
echo ============================================================
echo.

python manage.py runserver

pause
