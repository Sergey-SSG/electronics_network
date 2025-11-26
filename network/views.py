from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import NetworkNode, Product
from .serializers import (
    NetworkNodeCreateSerializer,
    NetworkNodeListSerializer,
    NetworkNodeSerializer,
    NetworkNodeUpdateSerializer,
    ProductSerializer,
)


class IsActiveEmployee(permissions.BasePermission):
    """
    Разрешение только для активных сотрудников
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_active


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["name", "model"]


class NetworkNodeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsActiveEmployee]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["country", "city", "node_type"]

    def get_queryset(self):
        queryset = NetworkNode.objects.all()
        country = self.request.query_params.get("country", None)
        if country:
            queryset = queryset.filter(country__iexact=country)
        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return NetworkNodeCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return NetworkNodeUpdateSerializer
        elif self.action == "list":
            return NetworkNodeListSerializer
        return NetworkNodeSerializer

    @action(detail=False, methods=["get"])
    def by_country(self, request):
        """
        Дополнительный endpoint для фильтрации по стране
        """
        country = request.query_params.get("country", "")
        nodes = NetworkNode.objects.filter(country__iexact=country)
        serializer = self.get_serializer(nodes, many=True)
        return Response(serializer.data)
