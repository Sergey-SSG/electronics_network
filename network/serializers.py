from rest_framework import serializers

from .models import NetworkNode, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class NetworkNodeSerializer(serializers.ModelSerializer):
    hierarchy_level = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    products_info = ProductSerializer(source="products", many=True, read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "name",
            "node_type",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
            "supplier_name",
            "products",
            "products_info",
            "debt_to_supplier",
            "created_at",
            "hierarchy_level",
        ]
        read_only_fields = ["debt_to_supplier", "created_at", "hierarchy_level"]


class NetworkNodeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NetworkNode
        fields = [
            "name",
            "node_type",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
            "products",
            "debt_to_supplier",
        ]


class NetworkNodeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NetworkNode
        fields = [
            "name",
            "node_type",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
            "products",
        ]
        # debt_to_supplier исключен из полей для обновления


class NetworkNodeListSerializer(serializers.ModelSerializer):
    hierarchy_level = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "name",
            "node_type",
            "email",
            "city",
            "country",
            "supplier_name",
            "hierarchy_level",
            "debt_to_supplier",
            "created_at",
            "product_count",
        ]

    def get_product_count(self, obj):
        return obj.products.count()
