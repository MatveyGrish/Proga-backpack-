"""
bnb.py — метод ветвей и границ (Branch and Bound) для задачи о рюкзаке.
"""

import time
from models import Item, Solution, W
from utils import (
    sort_by_unit_value_with_copy,
    compute_prefix_weights,
    compute_prefix_values,
    find_break_index,
    float_less_or_equal,
    float_equals,
)


# ============================================================================
# ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ДЛЯ РЕКУРСИВНОГО ПЕРЕБОРА
# ============================================================================

_best_value = 0.0              # лучшая найденная стоимость (рекорд)
_best_combination = None       # список bool: True = предмет взят
_current_combination = None    # текущее состояние в рекурсии
_nodes_explored = 0            # счётчик посещённых узлов

# Глобальные ссылки на данные (чтобы не передавать в рекурсию)
_g_items = []                  # отсортированный список предметов
_g_pref_w = []                 # префиксные суммы весов
_g_pref_v = []                 # префиксные суммы стоимостей


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

def solve(items: list[Item]) -> Solution:
    """
    Находит ТОЧНОЕ оптимальное решение методом ветвей и границ.

    Идея:
      1. Отбрасываем предметы, которые заведомо не влазят (w_i > W).
      2. Сортируем по убыванию удельной стоимости.
      3. Строим дерево решений: для каждого предмета — «брать» или «не брать».
      4. В каждом узле вычисляем ВЕРХНЮЮ ГРАНИЦУ (дробное продолжение).
      5. Если граница <= рекорда — ОТСЕКАЕМ ветку.
      6. Сначала идём в ветку «БРАТЬ» (быстрее находим высокий рекорд).

    Сложность:
      - Худший случай: O(2^N).
      - На практике отсечения работают и получается быстрее.

    Возвращает Solution с оптимальным набором предметов.
    """
    global _best_value, _best_combination, _current_combination
    global _nodes_explored, _g_items, _g_pref_w, _g_pref_v

    start_time = time.perf_counter()

    # --- Шаг 0: сброс глобальных переменных ---
    _best_value = 0.0
    _best_combination = None
    _nodes_explored = 0

    # --- Шаг 1: отбрасываем слишком тяжёлые предметы ---
    feasible = [it for it in items if it.weight <= W]

    # --- Шаг 2: сортируем по убыванию удельной стоимости ---
    _g_items = sort_by_unit_value_with_copy(feasible)

    # --- Шаг 3: префиксные суммы ---
    _g_pref_w = compute_prefix_weights(_g_items)
    _g_pref_v = compute_prefix_values(_g_items)

    # --- Шаг 4: начальный рекорд жадным алгоритмом ---
    greedy_sol = _greedy_solve(_g_items)
    _best_value = greedy_sol.total_value
    _best_combination = [False] * len(_g_items)
    for g_item in greedy_sol.items:
        for j, item in enumerate(_g_items):
            if item.index == g_item.index:
                _best_combination[j] = True
                break

    # --- Шаг 5: текущая комбинация ---
    _current_combination = [False] * len(_g_items)

    # --- Шаг 6: рекурсивный перебор ---
    _branch_and_bound(0, 0.0, 0.0)

    # --- Шаг 7: формирование результата ---
    chosen_items = []
    total_weight = 0.0
    for i, taken in enumerate(_best_combination):
        if taken:
            chosen_items.append(_g_items[i])
            total_weight += _g_items[i].weight

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    sol = Solution()
    sol.items = chosen_items
    sol.total_weight = total_weight
    sol.total_value = _best_value
    sol.elapsed_time = elapsed_ms
    sol.nodes_explored = _nodes_explored
    return sol


# ============================================================================
# РЕКУРСИВНАЯ ФУНКЦИЯ ПОИСКА
# ============================================================================

def _branch_and_bound(i: int, current_weight: float, current_value: float):
    """
    Рекурсивная функция перебора.

    Параметры:
        i              — индекс рассматриваемого предмета.
        current_weight — суммарный вес уже взятых предметов.
        current_value  — суммарная стоимость уже взятых предметов.
    """
    global _best_value, _best_combination, _nodes_explored

    _nodes_explored += 1

    # --- Обновление рекорда ---
    if current_value > _best_value:
        _best_value = current_value
        _best_combination = _current_combination[:]

    # --- Конец списка предметов ---
    if i >= len(_g_items):
        return

    # --- Вычисление верхней границы ---
    remaining = W - current_weight
    upper_bound = current_value + _fractional_bound(i, remaining)

    # --- Отсечение ---
    if upper_bound <= _best_value:
        return

    # --- Ветка «БРАТЬ» ---
    if float_less_or_equal(current_weight + _g_items[i].weight, W):
        _current_combination[i] = True
        _branch_and_bound(i + 1,
                          current_weight + _g_items[i].weight,
                          current_value + _g_items[i].value)
        _current_combination[i] = False  # backtracking

    # --- Ветка «НЕ БРАТЬ» ---
    _branch_and_bound(i + 1, current_weight, current_value)


# ============================================================================
# ВЫЧИСЛЕНИЕ ВЕРХНЕЙ ГРАНИЦЫ (ДРОБНОЕ ПРОДОЛЖЕНИЕ)
# ============================================================================

def _fractional_bound(start: int, remaining: float) -> float:
    """
    Максимальная стоимость, которую можно добрать из предметов [start..],
    если РАЗРЕШЕНО брать дробно.

    Использует префиксные суммы и бинарный поиск — O(log N).
    """
    if remaining <= 0.0 or start >= len(_g_items):
        return 0.0

    k = find_break_index(_g_pref_w, start, remaining)

    # Стоимость целых предметов start..k-1
    value_full = _g_pref_v[k] - _g_pref_v[start]

    if k >= len(_g_items):
        return value_full

    # Дробная часть предмета k
    weight_full = _g_pref_w[k] - _g_pref_w[start]
    remaining_frac = remaining - weight_full
    if _g_items[k].weight > 0:
        value_frac = _g_items[k].value * (remaining_frac / _g_items[k].weight)
    else:
        value_frac = 0.0

    return value_full + value_frac


# ============================================================================
# ВСТРОЕННЫЙ ЖАДНЫЙ (ДЛЯ НАЧАЛЬНОГО РЕКОРДА)
# ============================================================================

def _greedy_solve(items: list[Item]) -> Solution:
    """Упрощённый жадный алгоритм для получения начального рекорда."""
    chosen = []
    w, v = 0.0, 0.0
    for it in items:
        if float_less_or_equal(w + it.weight, W):
            chosen.append(it)
            w += it.weight
            v += it.value

    sol = Solution()
    sol.items = chosen
    sol.total_weight = w
    sol.total_value = v
    return sol