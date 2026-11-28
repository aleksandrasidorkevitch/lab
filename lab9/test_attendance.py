import unittest
from attendance import calculate_percentage, get_students_below_threshold

class TestAttendance(unittest.TestCase):
    
    # --- Тесты для calculate_percentage ---
    
    def test_normal_calculation(self):
        self.assertEqual(calculate_percentage(10, 8), 80.0)

    def test_zero_lessons(self):
        # Проверка деления на ноль (тот самый краевой случай из задания)
        with self.assertRaises(ValueError):
            calculate_percentage(0, 0)

    def test_negative_values(self):
        with self.assertRaises(ValueError):
            calculate_percentage(10, -1)

    def test_visited_more_than_total(self):
        with self.assertRaises(ValueError):
            calculate_percentage(5, 6)

    # --- Тесты для get_students_below_threshold ---

    def test_below_threshold_filtering(self):
        students = [
            {"name": "Иванов", "total": 10, "visited": 9}, # 90% - не попадает (порог 80)
            {"name": "Петров", "total": 10, "visited": 7}, # 70% - попадает
            {"name": "Сидоров", "total": 5, "visited": 5}  # 100% - не попадает
        ]
        result = get_students_below_threshold(students, threshold=80.0)
        self.assertEqual(result, ["Петров"])

    def test_threshold_edge_case(self):
        # Студент ровно на пороге (80) - не должен попадать в список "ниже порога"
        students = [{"name": "Смирнов", "total": 10, "visited": 8}]
        result = get_students_below_threshold(students, threshold=80.0)
        self.assertEqual(result, [])

    def test_student_with_zero_lessons(self):
        # ИИ часто забывает про студентов без занятий. Тест проверяет, что функция не падает.
        students = [{"name": "Новичок", "total": 0, "visited": 0}]
        result = get_students_below_threshold(students, threshold=50.0)
        self.assertEqual(result, [])

if __name__ == '__main__':
    unittest.main()