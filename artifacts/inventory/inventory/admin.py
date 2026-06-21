from django.contrib import admin
from .models import Category, Supplier, Product, StockMovement, PurchaseOrder, PurchaseOrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "description", "product_count", "created_at"]
    search_fields = ["name"]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["name", "contact_person", "email", "phone", "created_at"]
    search_fields = ["name", "email"]


class StockMovementInline(admin.TabularInline):
    model = StockMovement
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "category", "supplier", "quantity", "reorder_level", "unit_price", "is_active"]
    list_filter = ["category", "supplier", "is_active"]
    search_fields = ["name", "sku"]
    inlines = [StockMovementInline]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ["product", "movement_type", "quantity", "reference", "created_at"]
    list_filter = ["movement_type"]
    search_fields = ["product__name", "reference"]


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ["order_number", "supplier", "status", "order_date", "expected_date", "total_amount"]
    list_filter = ["status", "supplier"]
    inlines = [PurchaseOrderItemInline]
