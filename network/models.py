from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    model = models.CharField(max_length=255, verbose_name="Модель")
    release_date = models.DateField(verbose_name="Дата выхода на рынок")

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.model})"


class NetworkNode(models.Model):
    NODE_TYPES = (
        ("factory", "Завод"),
        ("retail_network", "Розничная сеть"),
        ("individual_entrepreneur", "Индивидуальный предприниматель"),
    )

    name = models.CharField(max_length=255, verbose_name="Название")
    node_type = models.CharField(
        max_length=25, choices=NODE_TYPES, verbose_name="Тип звена"
    )

    # Контактная информация
    email = models.EmailField(verbose_name="Email")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=255, verbose_name="Улица")
    house_number = models.CharField(max_length=10, verbose_name="Номер дома")

    # Связи
    supplier = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
        verbose_name="Поставщик",
    )
    products = models.ManyToManyField(
        Product, related_name="network_nodes", verbose_name="Продукты"
    )

    # Финансовая информация
    debt_to_supplier = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        default=0.00,
        verbose_name="Задолженность перед поставщиком",
    )

    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Время создания")

    class Meta:
        verbose_name = "Звено сети"
        verbose_name_plural = "Звенья сети"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_node_type_display()}: {self.name}"

    @property
    def hierarchy_level(self):
        """Вычисляет уровень иерархии"""
        if self.supplier is None:
            return 0  # Завод
        else:
            return self.supplier.hierarchy_level + 1

    def get_address(self):
        return f"{self.country}, {self.city}, {self.street}, {self.house_number}"
