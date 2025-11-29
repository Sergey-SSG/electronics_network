# Электронная торговая сеть!

Django REST API приложение для управления иерархической сетью по продаже электроники.

## Функциональность

- ✅ Иерархическая структура сети (Завод → Розничная сеть → ИП)
- ✅ CRUD операции через API
- ✅ Админ-панель с дополнительными функциями
- ✅ Фильтрация по стране и городу
- ✅ Управление задолженностями
- ✅ Авторизация и права доступа

## Технологии

- Python 3.8+
- Django 5.2+
- Django REST Framework
- PostgreSQL/SQLite
- Django Filter

## Установка

1. Клонируйте репозиторий
2. Создайте виртуальное окружение: `python -m venv venv`
3. Активируйте окружение: `venv\Scripts\activate` (Windows)
4. Установите зависимости: `pip install -r requirements.txt`
5. Настройте базу данных в `config/settings.py`
6. Примените миграции: `python manage.py migrate`
7. Создайте суперпользователя: `python manage.py createsuperuser`
8. Запустите сервер: `python manage.py runserver`

## API Endpoints

- `GET/POST /api/products/` - управление продуктами
- `GET/POST /api/network-nodes/` - управление звеньями сети
- `GET/PUT/DELETE /api/network-nodes/{id}/` - детальное управление
- `GET /api/network-nodes/?country=Россия` - фильтрация по стране
- `GET /api/network-nodes/?city=Москва` - фильтрация по городу

## Админ-панель

- Просмотр всех объектов
- Фильтры по типу, городу, стране
- Действие "Очистить задолженность"
- Ссылки на поставщиков

## Тестирование

```bash
python manage.py test network.tests