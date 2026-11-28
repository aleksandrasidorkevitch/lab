def calculate_percentage(total_lessons: int, visited_lessons: int) -> float:
    """Считает процент посещаемости."""
    if total_lessons == 0:
        raise ValueError("Количество занятий не может быть равно нулю (деление на ноль).")
    
    if total_lessons < 0 or visited_lessons < 0:
        raise ValueError("Количество занятий не может быть отрицательным.")
        
    if visited_lessons > total_lessons:
        raise ValueError("Посещенных занятий не может быть больше, чем всего занятий.")
        
    percentage = (visited_lessons / total_lessons) * 100
    return round(percentage, 2)

def get_students_below_threshold(students_data: list[dict], threshold: float) -> list[str]:
    """
    Возвращает список имен (или ID) студентов, чей процент посещаемости строго ниже порога.
    students_data: список словарей вида [{"name": "Иванов", "total": 10, "visited": 8}, ...]
    """
    if threshold < 0 or threshold > 100:
        raise ValueError("Порог должен быть в пределах от 0 до 100.")

    below_threshold = []
    for student in students_data:
        try:
            pct = calculate_percentage(student["total"], student["visited"])
            if pct < threshold:
                below_threshold.append(student["name"])
        except ValueError:
            # Если у студента нет занятий (total=0), пропускаем его
            continue
            
    return below_threshold