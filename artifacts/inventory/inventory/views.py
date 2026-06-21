from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count, F
from django.core.paginator import Paginator
from .models import Category, Supplier, Product, StockMovement, PurchaseOrder, PurchaseOrderItem
from .forms import (
    SignUpForm, CategoryForm, SupplierForm, ProductForm,
    StockMovementForm, PurchaseOrderForm, PurchaseOrderItemFormSet
)


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect("dashboard")
    else:
        form = SignUpForm()
    return render(request, "inventory/signup.html", {"form": form})


@login_required
def dashboard(request):
    total_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    total_suppliers = Supplier.objects.count()
    low_stock_products = Product.objects.filter(is_active=True, quantity__lte=F("reorder_level")).count()
    out_of_stock = Product.objects.filter(is_active=True, quantity=0).count()
    total_stock_value = Product.objects.filter(is_active=True).aggregate(
        total=Sum(F("quantity") * F("cost_price"))
    )["total"] or 0
    recent_movements = StockMovement.objects.select_related("product").order_by("-created_at")[:10]
    pending_orders = PurchaseOrder.objects.filter(status__in=["DRAFT", "ORDERED"]).count()
    low_stock_list = Product.objects.filter(is_active=True, quantity__lte=F("reorder_level")).order_by("quantity")[:5]
    context = {
        "total_products": total_products,
        "total_categories": total_categories,
        "total_suppliers": total_suppliers,
        "low_stock_products": low_stock_products,
        "out_of_stock": out_of_stock,
        "total_stock_value": total_stock_value,
        "recent_movements": recent_movements,
        "pending_orders": pending_orders,
        "low_stock_list": low_stock_list,
    }
    return render(request, "inventory/dashboard.html", context)


@login_required
def product_list(request):
    qs = Product.objects.select_related("category", "supplier").filter(is_active=True)
    q = request.GET.get("q", "")
    category_id = request.GET.get("category", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if category_id:
        qs = qs.filter(category_id=category_id)
    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get("page"))
    categories = Category.objects.all()
    return render(request, "inventory/product_list.html", {
        "page_obj": page, "categories": categories, "q": q, "category_id": category_id
    })


@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    movements = product.movements.order_by("-created_at")[:20]
    return render(request, "inventory/product_detail.html", {"product": product, "movements": movements})


@login_required
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' created successfully.")
            return redirect("product_list")
    else:
        form = ProductForm()
    return render(request, "inventory/product_form.html", {"form": form, "title": "Add Product"})


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' updated.")
            return redirect("product_detail", pk=pk)
    else:
        form = ProductForm(instance=product)
    return render(request, "inventory/product_form.html", {"form": form, "title": "Edit Product", "product": product})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        name = product.name
        product.is_active = False
        product.save()
        messages.success(request, f"Product '{name}' deactivated.")
        return redirect("product_list")
    return render(request, "inventory/confirm_delete.html", {"object": product, "type": "Product"})


@login_required
def category_list(request):
    categories = Category.objects.annotate(num_products=Count("product")).order_by("name")
    return render(request, "inventory/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category created.")
            return redirect("category_list")
    else:
        form = CategoryForm()
    return render(request, "inventory/simple_form.html", {"form": form, "title": "Add Category"})


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated.")
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "inventory/simple_form.html", {"form": form, "title": "Edit Category"})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Category deleted.")
        return redirect("category_list")
    return render(request, "inventory/confirm_delete.html", {"object": category, "type": "Category"})


@login_required
def supplier_list(request):
    suppliers = Supplier.objects.annotate(num_products=Count("product")).order_by("name")
    q = request.GET.get("q", "")
    if q:
        suppliers = suppliers.filter(Q(name__icontains=q) | Q(email__icontains=q))
    return render(request, "inventory/supplier_list.html", {"suppliers": suppliers, "q": q})


@login_required
def supplier_detail(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    products = supplier.product_set.filter(is_active=True)
    orders = supplier.orders.order_by("-created_at")[:10]
    return render(request, "inventory/supplier_detail.html", {
        "supplier": supplier, "products": products, "orders": orders
    })


@login_required
def supplier_create(request):
    if request.method == "POST":
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added.")
            return redirect("supplier_list")
    else:
        form = SupplierForm()
    return render(request, "inventory/simple_form.html", {"form": form, "title": "Add Supplier"})


@login_required
def supplier_update(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == "POST":
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier updated.")
            return redirect("supplier_detail", pk=pk)
    else:
        form = SupplierForm(instance=supplier)
    return render(request, "inventory/simple_form.html", {"form": form, "title": "Edit Supplier"})


@login_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == "POST":
        supplier.delete()
        messages.success(request, "Supplier deleted.")
        return redirect("supplier_list")
    return render(request, "inventory/confirm_delete.html", {"object": supplier, "type": "Supplier"})


@login_required
def stock_movement_list(request):
    movements = StockMovement.objects.select_related("product").order_by("-created_at")
    q = request.GET.get("q", "")
    mtype = request.GET.get("type", "")
    if q:
        movements = movements.filter(Q(product__name__icontains=q) | Q(reference__icontains=q))
    if mtype:
        movements = movements.filter(movement_type=mtype)
    paginator = Paginator(movements, 25)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "inventory/stock_movement_list.html", {
        "page_obj": page, "q": q, "mtype": mtype,
        "movement_types": StockMovement.MOVEMENT_TYPES
    })


@login_required
def stock_movement_create(request):
    if request.method == "POST":
        form = StockMovementForm(request.POST)
        if form.is_valid():
            movement = form.save()
            messages.success(request, f"Stock movement recorded for '{movement.product.name}'.")
            return redirect("stock_movement_list")
    else:
        product_id = request.GET.get("product")
        initial = {}
        if product_id:
            initial["product"] = product_id
        form = StockMovementForm(initial=initial)
    return render(request, "inventory/simple_form.html", {"form": form, "title": "Record Stock Movement"})


@login_required
def purchase_order_list(request):
    orders = PurchaseOrder.objects.select_related("supplier").order_by("-created_at")
    status = request.GET.get("status", "")
    if status:
        orders = orders.filter(status=status)
    paginator = Paginator(orders, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "inventory/purchase_order_list.html", {
        "page_obj": page, "status": status,
        "status_choices": PurchaseOrder.STATUS_CHOICES
    })


@login_required
def purchase_order_detail(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    items = order.items.select_related("product")
    return render(request, "inventory/purchase_order_detail.html", {"order": order, "items": items})


@login_required
def purchase_order_create(request):
    if request.method == "POST":
        form = PurchaseOrderForm(request.POST)
        formset = PurchaseOrderItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            order = form.save()
            formset.instance = order
            formset.save()
            messages.success(request, f"Purchase order {order.order_number} created.")
            return redirect("purchase_order_detail", pk=order.pk)
    else:
        form = PurchaseOrderForm()
        formset = PurchaseOrderItemFormSet()
    return render(request, "inventory/purchase_order_form.html", {
        "form": form, "formset": formset, "title": "Create Purchase Order"
    })


@login_required
def purchase_order_update(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    if request.method == "POST":
        form = PurchaseOrderForm(request.POST, instance=order)
        formset = PurchaseOrderItemFormSet(request.POST, instance=order)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "Purchase order updated.")
            return redirect("purchase_order_detail", pk=pk)
    else:
        form = PurchaseOrderForm(instance=order)
        formset = PurchaseOrderItemFormSet(instance=order)
    return render(request, "inventory/purchase_order_form.html", {
        "form": form, "formset": formset, "title": "Edit Purchase Order", "order": order
    })


@login_required
def purchase_order_delete(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    if request.method == "POST":
        order.delete()
        messages.success(request, "Purchase order deleted.")
        return redirect("purchase_order_list")
    return render(request, "inventory/confirm_delete.html", {"object": order, "type": "Purchase Order"})


@login_required
def low_stock_report(request):
    products = Product.objects.filter(
        is_active=True, quantity__lte=F("reorder_level")
    ).select_related("category", "supplier").order_by("quantity")
    return render(request, "inventory/low_stock_report.html", {"products": products})
