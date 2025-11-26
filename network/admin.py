from django.contrib import admin
from django.utils.html import format_html

from .models import NetworkNode, Product


class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "model", "release_date"]
    list_filter = ["release_date"]
    search_fields = ["name", "model"]


class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "node_type",
        "hierarchy_level",
        "email",
        "city",
        "debt_to_supplier",
        "created_at",
        "supplier_link",
    ]
    list_filter = ["node_type", "city", "country", "created_at"]
    search_fields = ["name", "email", "city", "country"]
    actions = ["clear_debt"]

    def supplier_link(self, obj):
        if obj.supplier:
            url = f"/admin/network/networknode/{obj.supplier.id}/change/"
            return format_html('<a href="{}">{}</a>', url, obj.supplier.name)
        return "-"

    supplier_link.short_description = "Поставщик"

    def hierarchy_level(self, obj):
        return obj.hierarchy_level

    hierarchy_level.short_description = "Уровень иерархии"

    @admin.action(description="Очистить задолженность перед поставщиком")
    def clear_debt(self, request, queryset):
        updated_count = queryset.update(debt_to_supplier=0)
        self.message_user(
            request, f"Задолженность очищена для {updated_count} объектов"
        )

    fieldsets = (
        ("Основная информация", {"fields": ("name", "node_type", "supplier")}),
        (
            "Контактная информация",
            {"fields": ("email", "country", "city", "street", "house_number")},
        ),
        ("Продукты", {"fields": ("products",)}),
        ("Финансовая информация", {"fields": ("debt_to_supplier",)}),
    )

    readonly_fields = ["created_at"]


admin.site.register(Product, ProductAdmin)
admin.site.register(NetworkNode, NetworkNodeAdmin)
