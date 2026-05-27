"""
models.py — структуры данных и константы для задачи о рюкзаке.
"""

import time

# ============================================================================
# КОНСТАНТЫ
# ============================================================================

W = 1.0             # фиксированная вместимость рюкзака (по условию задания)
EPSILON = 1e-9      # допустимая погрешность при сравнении float64

# ============================================================================
# КЛАССЫ ДАННЫХ
# ============================================================================

class Item:
    """Один предмет."""
    def __init__(self, index: int, weight: float, value: float):
        self.index = index            # исходный номер (до сортировки)
        self.weight = weight          # вес в интервале (0, 1)
        self.value = value            # стоимость в интервале (1, X)
        self.unit_value = value / weight  # удельная стоимость (ценность на единицу веса)

    def __repr__(self):
        return f"Item({self.index}, w={self.weight:.4f}, v={self.value:.4f})"


class Solution:
    """Результат работы алгоритма."""
    def __init__(self):
        self.items = []              # список выбранных предметов
        self.total_weight = 0.0      # суммарный вес
        self.total_value = 0.0       # суммарная стоимость
        self.elapsed_time = 0.0      # время работы (в миллисекундах)
        self.nodes_explored = 0      # число посещённых узлов (для BnB)


class ExperimentResult:
    """Одна строка сводной таблицы эксперимента."""
    def __init__(self):
        self.N = 0                   # количество предметов
        self.X = 0.0                 # верхняя граница стоимости
        self.distribution = ""       # тип распределения: uniform / normal
        self.greedy_value = 0.0
        self.greedy_time_ms = 0.0
        self.bnb_value = 0.0
        self.bnb_time_ms = 0.0
        self.bnb_nodes = 0
        self.error_percent = 0.0
        self.is_optimal = False