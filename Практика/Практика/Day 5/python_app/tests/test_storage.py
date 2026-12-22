import json
import tempfile
import unittest
from pathlib import Path

from taskflow.exceptions import StorageError
from taskflow.models import Task
from taskflow.storage import JsonStorage


class JsonStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "tasks.json"
        self.storage = JsonStorage(self.path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_missing_file_returns_empty_list(self) -> None:
        self.assertEqual(self.storage.load_all(), [])

    def test_round_trip_preserves_all_fields_and_cyrillic(self) -> None:
        original = [Task(1, "Задача: проверить ёлку", 4, False, ["учёба", "важно"])]
        self.assertTrue(self.storage.save_all(original))
        self.assertEqual(self.storage.load_all(), original)
        self.assertIn("Задача", self.path.read_text(encoding="utf-8"))

    def test_backup_is_created_before_overwrite(self) -> None:
        first = [Task(1, "Первая версия", 1)]
        second = [Task(2, "Вторая версия", 2)]
        self.storage.save_all(first)
        self.storage.save_all(second)
        backup = self.path.with_name("tasks.bak")
        self.assertTrue(backup.exists())
        self.assertEqual(json.loads(backup.read_text(encoding="utf-8"))[0]["title"], "Первая версия")
        self.assertEqual(self.storage.load_all(), second)

    def test_corrupt_json_raises_storage_error(self) -> None:
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(StorageError):
            self.storage.load_all()

    def test_wrong_schema_raises_storage_error(self) -> None:
        self.path.write_text('[{"id": "not-an-int"}]', encoding="utf-8")
        with self.assertRaises(StorageError):
            self.storage.load_all()


if __name__ == "__main__":
    unittest.main()
