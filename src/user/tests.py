from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from .models import TelegramUser


class TelegramUserTests(TestCase):
    def test_persists_large_telegram_id_and_optional_fields(self):
        user = TelegramUser.objects.create(
            telegram_id=5_000_000_001, first_name="Test"
        )
        user.refresh_from_db()

        self.assertEqual(user.telegram_id, 5_000_000_001)
        self.assertEqual(user.first_name, "Test")
        self.assertIsNone(user.username)
        self.assertIsNone(user.last_name)
        self.assertIsNone(user.phone_number)
        self.assertIsNotNone(user.joined_at)
        self.assertTrue(timezone.is_aware(user.joined_at))

    def test_string_representation_uses_username_when_available(self):
        user = TelegramUser(telegram_id=101, first_name="Test", username="demo")
        self.assertEqual(str(user), "demo")

    def test_string_representation_falls_back_to_telegram_id(self):
        user = TelegramUser(telegram_id=101, first_name="Test")
        self.assertEqual(str(user), "101")
        user.username = ""
        self.assertEqual(str(user), "101")

    def test_telegram_id_is_unique_at_database_level(self):
        TelegramUser.objects.create(telegram_id=101, first_name="First")

        with self.assertRaises(IntegrityError), transaction.atomic():
            TelegramUser.objects.create(telegram_id=101, first_name="Second")

        self.assertEqual(TelegramUser.objects.filter(telegram_id=101).count(), 1)
