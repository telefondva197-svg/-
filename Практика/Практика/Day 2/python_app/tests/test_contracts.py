import unittest
from taskflow.models import Priority, Task, TaskStatus
from taskflow.stubs import TaskManagerStub


class ContractsSmokeTests(unittest.TestCase):
    def test_task_defaults_and_status(self) -> None:
        task = Task(1, "Тест")
        self.assertEqual(task.priority, Priority.NORMAL)
        self.assertFalse(task.is_done)
        self.assertEqual(task.status, TaskStatus.OPEN)

    def test_stub_crud_surface_and_tag_filter(self) -> None:
        manager = TaskManagerStub()
        self.assertEqual(len(manager.get_all()), 2)
        self.assertEqual(manager.get_by_id(1).title, "Подготовить отчёт")  # type: ignore[union-attr]
        self.assertEqual(len(manager.filter_by_tag("работа")), 1)
        self.assertTrue(manager.delete_task(1))
        self.assertIsNone(manager.get_by_id(404))


if __name__ == "__main__":
    unittest.main()
