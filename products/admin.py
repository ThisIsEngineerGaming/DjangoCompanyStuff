"""The standard Django admin: /admin/."""
from django.contrib import admin
from django.utils.html import format_html

from panel.forms import ProductForm

from .models import Category, Order, Product

admin.site.site_header = 'Slippery Company: адміністрування'
admin.site.site_title = 'Slippery Company'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'sort_order']
    search_fields = ['name']
    prepopulated_fields = {'slug': ['name']}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm  # the same price check as in /panel/
    list_display = ['preview', 'name', 'category', 'price', 'stock']
    list_display_links = ['preview', 'name']
    list_filter = ['category']
    search_fields = ['name', 'description']
    readonly_fields = ['preview']
    prepopulated_fields = {'slug': ['name']}

    @admin.display(description='Photo')
    def preview(self, product):
        if not product.picture_url:
            return '—'
        return format_html('<img src="{}" alt="" style="width:60px;height:60px;object-fit:cover">',
                           product.picture_url)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at', 'product_name', 'quantity', 'customer_name', 'status']
    list_filter = ['status']
    search_fields = ['product_name', 'customer_name', 'email']
    # As in /panel/: only the status of an order may be changed.
    readonly_fields = ['product', 'product_name', 'unit_price', 'quantity',
                       'customer_name', 'phone', 'email', 'created_at']

    def has_add_permission(self, request):
        return False
