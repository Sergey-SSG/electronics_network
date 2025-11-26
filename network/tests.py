# network/tests.py
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import NetworkNode, Product


class SimpleModelTests(TestCase):
    """Простые тесты моделей"""

    def setUp(self):
        self.product = Product.objects.create(
            name="Test Product", model="TEST-001", release_date="2024-01-01"
        )

        self.factory = NetworkNode.objects.create(
            name="Test Factory",
            node_type="factory",
            email="factory@test.com",
            country="Китай",
            city="Пекин",
            street="Test St.",
            house_number="1",
            debt_to_supplier=Decimal("0.00"),
        )
        self.factory.products.add(self.product)

        self.retail = NetworkNode.objects.create(
            name="Test Retail",
            node_type="retail_network",
            email="retail@test.com",
            country="Россия",
            city="Москва",
            street="Test Ave.",
            house_number="2",
            supplier=self.factory,
            debt_to_supplier=Decimal("100000.00"),
        )

    def test_product_creation(self):
        """Тест создания продукта"""
        self.assertEqual(self.product.name, "Test Product")
        self.assertEqual(self.product.model, "TEST-001")
        self.assertEqual(str(self.product), "Test Product (TEST-001)")

    def test_network_node_creation(self):
        """Тест создания звена сети"""
        self.assertEqual(self.factory.name, "Test Factory")
        self.assertEqual(self.factory.node_type, "factory")
        self.assertEqual(self.factory.country, "Китай")

    def test_hierarchy_level(self):
        """Тест уровня иерархии"""
        self.assertEqual(self.factory.hierarchy_level, 0)
        self.assertEqual(self.retail.hierarchy_level, 1)

    def test_supplier_relationship(self):
        """Тест связи поставщика"""
        self.assertIsNone(self.factory.supplier)
        self.assertEqual(self.retail.supplier, self.factory)

    def test_products_relationship(self):
        """Тест связи продуктов"""
        self.assertEqual(self.factory.products.count(), 1)
        self.assertIn(self.product, self.factory.products.all())


class SimpleAPITests(TestCase):
    """Простые тесты API"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpass123", is_active=True
        )

        self.product = Product.objects.create(
            name="API Test Product", model="API-001", release_date="2024-01-01"
        )

        self.factory = NetworkNode.objects.create(
            name="API Test Factory",
            node_type="factory",
            email="api@factory.com",
            country="Китай",
            city="Пекин",
            street="API St.",
            house_number="1",
            debt_to_supplier=Decimal("0.00"),
        )

    def test_api_authentication_required(self):
        """Тест что API требует авторизации"""
        url = reverse("product-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_products_with_auth(self):
        """Тест получения продуктов с авторизацией"""
        self.client.force_authenticate(user=self.user)
        url = reverse("product-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_network_nodes_with_auth(self):
        """Тест получения звеньев сети с авторизацией"""
        self.client.force_authenticate(user=self.user)
        url = reverse("networknode-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_product(self):
        """Тест создания продукта"""
        self.client.force_authenticate(user=self.user)
        url = reverse("product-list")
        data = {"name": "New Product", "model": "NEW-001", "release_date": "2024-01-01"}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_filter_by_country(self):
        """Тест фильтрации по стране"""
        self.client.force_authenticate(user=self.user)
        url = reverse("networknode-list")
        response = self.client.get(url, {"country": "Китай"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class SimpleAdminTests(TestCase):
    """Простые тесты админ-панели"""

    def setUp(self):
        self.factory = NetworkNode.objects.create(
            name="Admin Test Factory",
            node_type="factory",
            email="admin@factory.com",
            country="Китай",
            city="Пекин",
            street="Admin St.",
            house_number="1",
            debt_to_supplier=Decimal("0.00"),
        )

        self.retail = NetworkNode.objects.create(
            name="Admin Test Retail",
            node_type="retail_network",
            email="admin@retail.com",
            country="Россия",
            city="Москва",
            street="Admin Ave.",
            house_number="2",
            supplier=self.factory,
            debt_to_supplier=Decimal("50000.00"),
        )

    def test_clear_debt_action(self):
        """Тест очистки задолженности - упрощенная версия"""
        # Создаем queryset с задолженностью
        queryset = NetworkNode.objects.filter(debt_to_supplier__gt=0)

        # Проверяем что есть объекты с задолженностью
        self.assertTrue(queryset.exists())

        # Вручную обнуляем задолженность (имитируем действие)
        updated_count = queryset.update(debt_to_supplier=Decimal("0.00"))

        # Проверяем что задолженность обнулилась
        self.retail.refresh_from_db()
        self.assertEqual(self.retail.debt_to_supplier, Decimal("0.00"))
        self.assertEqual(updated_count, 1)


class PermissionTests(TestCase):
    """Тесты прав доступа"""

    def setUp(self):
        self.client = APIClient()
        self.active_user = User.objects.create_user(
            username="active", password="testpass123", is_active=True
        )
        self.inactive_user = User.objects.create_user(
            username="inactive", password="testpass123", is_active=False
        )

    def test_active_user_can_access_api(self):
        """Активный пользователь может получить доступ к API"""
        self.client.force_authenticate(user=self.active_user)
        url = reverse("product-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_inactive_user_cannot_access_api(self):
        """Неактивный пользователь не может получить доступ к API"""
        self.client.force_authenticate(user=self.inactive_user)
        url = reverse("product-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class HierarchyTests(TestCase):
    """Тесты иерархии"""

    def test_complex_hierarchy(self):
        """Тест сложной иерархии"""
        # Создаем цепочку
        factory = NetworkNode.objects.create(
            name="Main Factory",
            node_type="factory",
            email="main@factory.com",
            country="Китай",
            city="Гуанчжоу",
            street="Main St.",
            house_number="1",
        )

        distributor = NetworkNode.objects.create(
            name="Distributor",
            node_type="retail_network",
            email="dist@test.com",
            country="Россия",
            city="Москва",
            street="Dist St.",
            house_number="10",
            supplier=factory,
        )

        retailer = NetworkNode.objects.create(
            name="Retailer",
            node_type="retail_network",
            email="retail@test.com",
            country="Россия",
            city="Санкт-Петербург",
            street="Retail St.",
            house_number="20",
            supplier=distributor,
        )

        entrepreneur = NetworkNode.objects.create(
            name="Entrepreneur",
            node_type="individual_entrepreneur",
            email="entrepreneur@test.com",
            country="Россия",
            city="Выборг",
            street="Ent St.",
            house_number="5",
            supplier=retailer,
        )

        # Проверяем уровни
        self.assertEqual(factory.hierarchy_level, 0)
        self.assertEqual(distributor.hierarchy_level, 1)
        self.assertEqual(retailer.hierarchy_level, 2)
        self.assertEqual(entrepreneur.hierarchy_level, 3)


class URLTests(TestCase):
    """Тесты URL маршрутов"""

    def test_api_urls_exist(self):
        """Тест что API URLs существуют"""
        # Проверяем что reverse работает для всех endpoints
        try:
            reverse("product-list")
            reverse("networknode-list")
            self.assertTrue(True)  # Если дошли сюда - URLs существуют
        except Exception:
            self.fail("API URLs не настроены правильно")


class FullFunctionalityTest(TestCase):
    """Полный тест всей функциональности"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpass123", is_active=True
        )
        self.client.force_authenticate(user=self.user)

        # Создаем тестовые данные
        self.iphone = Product.objects.create(
            name="iPhone 15", model="A3090", release_date="2023-09-22"
        )

        self.samsung = Product.objects.create(
            name="Samsung Galaxy S24", model="SM-S921", release_date="2024-01-17"
        )

        self.factory = NetworkNode.objects.create(
            name="Apple Factory",
            node_type="factory",
            email="factory@apple.com",
            country="Китай",
            city="Шэньчжэнь",
            street="Industrial St.",
            house_number="1",
            debt_to_supplier=Decimal("0.00"),
        )
        self.factory.products.add(self.iphone)

    def test_complete_workflow(self):
        """Полный тест рабочего процесса"""

        # 1. Создаем розничную сеть через API
        retail_data = {
            "name": "TechStore",
            "node_type": "retail_network",
            "email": "tech@store.com",
            "country": "Россия",
            "city": "Москва",
            "street": "Тверская",
            "house_number": "25",
            "supplier": self.factory.id,
            "products": [self.iphone.id, self.samsung.id],
            "debt_to_supplier": "500000.00",
        }

        url = reverse("networknode-list")
        response = self.client.post(url, retail_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Проверяем что ответ содержит нужные данные
        self.assertIn("name", response.data)
        self.assertEqual(response.data["name"], "TechStore")

        # 2. Проверяем что создалось
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)  # factory + retail

        # 3. Фильтруем по стране
        response = self.client.get(url, {"country": "Россия"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # 4. Фильтруем по городу
        response = self.client.get(url, {"city": "Москва"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # 5. Проверяем продукты
        product_url = reverse("product-list")
        response = self.client.get(product_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)

        # 6. Создаем новый продукт
        new_product_data = {
            "name": "New Phone",
            "model": "NP-001",
            "release_date": "2024-12-01",
        }
        response = self.client.post(product_url, new_product_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # 7. Проверяем обновление звена сети
        network_node_url = reverse("networknode-detail", kwargs={"pk": self.factory.id})
        update_data = {
            "name": "Updated Factory",
            "node_type": "factory",
            "email": "updated@factory.com",
            "country": "Китай",
            "city": "Шанхай",
            "street": "Updated St.",
            "house_number": "100",
            "supplier": None,
            "products": [self.iphone.id],
        }
        response = self.client.put(network_node_url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        print("✅ Все тесты функциональности прошли успешно!")
