from django.contrib import admin
from .models import Packages, Product, Order, Product_details, MyCart


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'date', 'payment_type', 'created_at')
    list_filter = ('payment_type', 'date')
    search_fields = ('name', 'payment_type')
    ordering = ('-date', '-id')


@admin.register(Packages)
class PackagesAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'price', 'duration', 'access_hours',
        'classes_per_week', 'membership_duration',
        'drinking_package', 'personal_instructor'
    )
    search_fields = ('title', 'instruments', 'membership_duration')
    list_filter = ('membership_duration',)
    ordering = ('price',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number', 'user', 'package_title', 'product', 'package', 'quantity',
        'package_price', 'status', 'payment_status', 'payment_method', 'booking_date'
    )
    list_filter = ('status', 'payment_status', 'payment_method', 'booking_date')
    search_fields = (
        'order_number', 'user__username', 'user__email', 'package_title',
        'product__name', 'package__title', 'razorpay_payment_id', 'razorpay_order_id'
    )
    ordering = ('-booking_date',)
    readonly_fields = ('booking_date',)
    fieldsets = (
        ('Order & Customer', {
            'fields': ('user', 'product', 'package', 'quantity', 'order_number')
        }),
        ('Snapshot & Pricing', {
            'description': 'Leave blank to auto-fill automatically from the selected Product or Package.',
            'fields': ('package_title', 'package_price', 'package_duration')
        }),
        ('Payment & Status', {
            'fields': ('status', 'payment_status', 'payment_method', 'notes', 'booking_date')
        }),
        ('Gateway References (Optional)', {
            'classes': ('collapse',),
            'fields': ('razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature')
        }),
    )


@admin.register(Product_details)
class ProductDetailsAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'price', 'stock', 'created_at', 'updated_at')
    list_editable = ('price', 'stock')
    search_fields = ('product', 'detail')
    list_filter = ('created_at',)
    ordering = ('-id',)


@admin.register(MyCart)
class MyCartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'item_type', 'product', 'package', 'quantity', 'price', 'added_at')
    list_filter = ('item_type', 'added_at')
    search_fields = ('user__username', 'user__email', 'product__product', 'package__title')
    ordering = ('-added_at',)



