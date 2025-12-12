from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from users.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = 'Создает тестовых пользователей'

    def handle(self, *args, **options):
        users_data = [
            {
                'username': 'owner1',
                'email': 'owner@example.com',
                'password': 'password123',
            },
            {
                'username': 'executor1',
                'email': 'executor1@example.com',
                'password': 'password123',
            },
            {
                'username': 'executor2',
                'email': 'executor2@example.com',
                'password': 'password123',
            },
        ]

        created_users = []
        existing_users = []

        for user_data in users_data:
            username = user_data['username']

            if User.objects.filter(username=username).exists():
                user = User.objects.get(username=username)
                user.set_password(user_data['password'])
                user.email = user_data['email']
                user.save()
                existing_users.append(username)
                self.stdout.write(
                    self.style.WARNING(f'Обновлен пользователь: {username}')
                )
            else:
                user = User.objects.create_user(
                    username=username,
                    email=user_data['email'],
                    password=user_data['password'],
                )
                created_users.append(username)
                self.stdout.write(
                    self.style.SUCCESS(f'Создан пользователь: {username}')
                )

            if not hasattr(user, 'profile'):
                UserProfile.objects.create(user=user)
                self.stdout.write(f'  Создан профиль для {username}')

        if created_users:
            self.stdout.write(
                self.style.SUCCESS(f'\nСоздано пользователей: {len(created_users)}')
            )
        if existing_users:
            self.stdout.write(
                self.style.WARNING(f'Обновлено пользователей: {len(existing_users)}')
            )

        self.stdout.write('\nДанные для входа:')
        self.stdout.write('-' * 20)
        for user_data in users_data:
            self.stdout.write(f"Логин: {user_data['username']}")
            self.stdout.write(f"Пароль: {user_data['password']}")
            self.stdout.write(f"Email: {user_data['email']}")
            self.stdout.write('-' * 20)
