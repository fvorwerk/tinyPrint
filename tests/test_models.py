import unittest
from src.models import Task

class TestTask(unittest.TestCase):
    def setUp(self):
        Task.init_db()

    def test_create_task(self):
        task = Task(title='Test Task', status='to do', estimated_time=30)
        task.save()
        self.assertIsNotNone(task.id)

    def test_get_all(self):
        tasks = Task.get_all()
        self.assertIsInstance(tasks, list)

if __name__ == '__main__':
    unittest.main()