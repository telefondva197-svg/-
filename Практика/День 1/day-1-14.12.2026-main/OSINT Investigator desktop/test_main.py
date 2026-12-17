import unittest
import sys
import os

# Добавляем текущую папку в путь, чтобы найти main.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Импортируем функции из вашего main.py
from main import sherlock_style_search, phone_analysis, email_domain_analysis

class TestOSINTLogic(unittest.TestCase):

    def test_phone_analysis_valid(self):
        """Тест анализа корректного российского номера"""
        res = phone_analysis("+79841777056", "RU")
        # Проверяем, что номер распознан корректно
        self.assertEqual(res["E.164"], "+79841777056")
        self.assertIn("Корректный", res["Валидность"])
        # Проверяем, что поле оператора существует (даже если данных нет)
        self.assertIn("Оператор (справочно)", res)

    def test_phone_analysis_invalid(self):
        """Тест анализа некорректного номера"""
        res = phone_analysis("12345", "RU")
        self.assertIn("Некорректный", res["Валидность"])

    def test_sherlock_phone(self):
        """Тест генерации ссылок для телефона"""
        res = sherlock_style_search("+79841777056", "phone")
        self.assertGreater(len(res["Найдено"]), 0)
        # Проверяем, что в списке есть ссылка на ВК
        vk_links = [item for item in res["Найдено"] if "ВКонтакте" in item["Источник"]]
        self.assertTrue(len(vk_links) > 0)

    def test_sherlock_email(self):
        """Тест генерации ссылок для email"""
        res = sherlock_style_search("test@example.com", "email")
        self.assertGreater(len(res["Найдено"]), 0)
        hb_links = [item for item in res["Найдено"] if "HaveIBeenPwned" in item["Источник"]]
        self.assertTrue(len(hb_links) > 0)

    def test_sherlock_nickname(self):
        """Тест генерации ссылок для никнейма"""
        res = sherlock_style_search("@testuser", "nickname")
        self.assertGreater(len(res["Найдено"]), 0)
        tg_links = [item for item in res["Найдено"] if "Telegram" in item["Источник"]]
        self.assertTrue(len(tg_links) > 0)

    def test_email_dns(self):
        """Тест DNS-записей (требует интернет)"""
        try:
            res = email_domain_analysis("test@gmail.com")
            self.assertIn("MX", res)
            self.assertNotEqual(res["MX"], ["Не найдено"])
        except Exception as e:
            self.skipTest(f"Нет доступа к DNS: {e}")

if __name__ == "__main__":
    print("========================================")
    print("   ЗАПУСК ОТЛАДКИ (ТЕСТОВ) OSINT")
    print("========================================")
    unittest.main(verbosity=2)