from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Сбрасывает и загружает тестовые данные"

    def handle(self, *args, **options):
        # Сбрасываем данные
        call_command("flush", "--noinput")

        # Применяем миграции
        call_command("migrate")

        # Создаем суперпользователя
        from django.contrib.auth.models import User

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@mail.ru", "admin")

        # Загружаем фикстуры
        call_command("loaddata", "products.json", "network_nodes.json")

        self.stdout.write(self.style.SUCCESS("✅ Данные успешно сброшены и загружены!"))
