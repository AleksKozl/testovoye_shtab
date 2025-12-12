from __future__ import annotations

import logging
from collections.abc import Callable

from django.http import HttpRequest, HttpResponse
from rest_framework.authtoken.models import Token

from users.models import UserProfile

logger = logging.getLogger(__name__)


class SaveLastIPMiddleware:
    """
    Middleware для сохранения последнего IP пользователя
    при каждом запросе к API
    """

    def __init__(self, get_response: Callable):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)

        user = getattr(request, "user", None)

        if user and user.is_authenticated:
            ip = self._get_client_ip(request)
            logger.info(f"Аутентифицированный пользователь {user.username}, IP: {ip}")
            self._save_profile_ip(user, ip)
            return response

        token_user = self._get_user_from_auth_header(request)
        if token_user:
            ip = self._get_client_ip(request)
            logger.info(f"Пользователь по токену {token_user.username}, IP: {ip}")
            self._save_profile_ip(token_user, ip)

        return response

    @staticmethod
    def _get_client_ip(request: HttpRequest) -> str:
        """
        Возвращает IP клиента
        """
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            logger.info(f"X-Forwarded-For found: {x_forwarded_for}")
            return x_forwarded_for.split(",")[0].strip()

        remote_addr = request.META.get("REMOTE_ADDR", "")
        logger.info(f"Using REMOTE_ADDR: {remote_addr}")
        return remote_addr

    @staticmethod
    def _get_user_from_auth_header(request: HttpRequest) -> UserProfile | None:
        """
        Попытка достать пользователя по заголовку Authorization: Token <key>
        Возвращает user или None
        """
        auth = request.META.get("HTTP_AUTHORIZATION")
        if not auth:
            return None

        auth_parts = auth.split()
        if len(auth_parts) != 2:
            return None

        scheme, token_key = auth_parts
        if scheme.lower() != "token":
            return None

        try:
            token_obj = Token.objects.select_related("user").get(key=token_key)
            return token_obj.user
        except Token.DoesNotExist:
            return None

    @staticmethod
    def _save_profile_ip(user: UserProfile, ip: str) -> None:
        try:
            profile = user.profile
        except UserProfile.DoesNotExist:
            UserProfile.objects.create(user=user, last_ip=ip)
            logger.info(f"Создан профиль для {user.username} с IP: {ip}")
            return

        if profile.last_ip != ip:
            profile.last_ip = ip
            profile.save(update_fields=["last_ip"])
            logger.info(f"Обновлен IP для {user.username}: {ip}")
        else:
            logger.info(f"IP для {user.username} не изменился: {ip}")
