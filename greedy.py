"""
greedy.py — жадный алгоритм для задачи о рюкзаке.
"""

import time
from models import Item, Solution, W
from utils import sort_by_unit_value_with_copy, float_less_or_equal


def solve(items: list[Item]) -> Solution:
    """
    Жадный алгоритм по удельной стоимости.

    Идея:
      1. Сортируем предметы по убыванию удельной стоимости (value/weight).
      2. Идём по отсортированному списку и берём всё, что влазит.

    Сложность: O(N log N).

    Возвращает Solution с выбранными предметами, суммарным весом,
    стоимостью и временем выполнения.
    """
    start_time = time.perf_counter()

    # Сортируем копию, чтобы не трогать оригинал
    sorted_items = sort_by_unit_value_with_copy(items)

    chosen = []
    current_weight = 0.0
    current_value = 0.0

    for item in sorted_items:
        if float_less_or_equal(current_weight + item.weight, W):
            chosen.append(item)
            current_weight += item.weight
            current_value += item.value

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    sol = Solution()
    sol.items = chosen
    sol.total_weight = current_weight
    sol.total_value = current_value
    sol.elapsed_time = elapsed_ms
    sol.nodes_explored = 0
    return sol


def solve_improved(items: list[Item]) -> Solution:
    """
    Улучшенный жадный алгоритм.

    Сравнивает два варианта:
      1) Обычный жадный по удельной стоимости.
      2) Один самый дорогой предмет, который влазит.

    Выбирает лучший из двух.

    Сложность: O(N log N).
    """
    start_time = time.perf_counter()

    # --- Вариант 1: обычный жадный ---
    sorted_items = sort_by_unit_value_with_copy(items)
    chosen_greedy = []
    w1, v1 = 0.0, 0.0
    for item in sorted_items:
        if float_less_or_equal(w1 + item.weight, W):
            chosen_greedy.append(item)
            w1 += item.weight
            v1 += item.value

    # --- Вариант 2: один самый дорогой предмет ---
    best_single = None
    max_single_value = 0.0
    for item in items:
        if item.weight <= W and item.value > max_single_value:
            max_single_value = item.value
            best_single = item

    # --- Выбираем лучший ---
    if best_single is not None and max_single_value > v1:
        chosen = [best_single]
        final_weight = best_single.weight
        final_value = best_single.value
    else:
        chosen = chosen_greedy
        final_weight = w1
        final_value = v1

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    sol = Solution()
    sol.items = chosen
    sol.total_weight = final_weight
    sol.total_value = final_value
    sol.elapsed_time = elapsed_ms
    sol.nodes_explored = 0
    return sol