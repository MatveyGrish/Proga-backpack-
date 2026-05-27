"""
utils.py — вспомогательные функции: сортировка, сравнение float, префиксные суммы.
"""

from models import Item, EPSILON


# ============================================================================
# СОРТИРОВКА ПО УДЕЛЬНОЙ СТОИМОСТИ
# ============================================================================

def sort_by_unit_value(items: list[Item]) -> None:
    """Сортирует предметы по убыванию удельной стоимости НА МЕСТЕ."""
    items.sort(key=lambda it: it.unit_value, reverse=True)


def sort_by_unit_value_with_copy(items: list[Item]) -> list[Item]:
    """Возвращает НОВЫЙ отсортированный список, не меняя исходный."""
    copied = items[:]
    sort_by_unit_value(copied)
    return copied


# ============================================================================
# ПРЕФИКСНЫЕ СУММЫ
# ============================================================================

def compute_prefix_weights(items: list[Item]) -> list[float]:
    """pref[i] = сумма весов первых i предметов (pref[0] = 0)."""
    pref = [0.0]
    for it in items:
        pref.append(pref[-1] + it.weight)
    return pref


def compute_prefix_values(items: list[Item]) -> list[float]:
    """pref[i] = сумма стоимостей первых i предметов."""
    pref = [0.0]
    for it in items:
        pref.append(pref[-1] + it.value)
    return pref


# ============================================================================
# БИНАРНЫЙ ПОИСК ТОЧКИ РАЗРЫВА
# ============================================================================

def find_break_index(pref_w: list[float], start: int, remaining: float) -> int:
    """
    Ищет индекс первого предмета (начиная с start),
    который НЕ влазит целиком в оставшееся место remaining.
    Возвращает индекс k: предметы start..k-1 влазят, k-й уже нет.
    """
    n = len(pref_w) - 1  # количество предметов
    lo, hi = start, n
    while lo < hi:
        mid = (lo + hi) // 2
        if pref_w[mid + 1] - pref_w[start] > remaining:
            hi = mid
        else:
            lo = mid + 1
    return lo


# ============================================================================
# БЕЗОПАСНОЕ СРАВНЕНИЕ FLOAT
# ============================================================================

def float_equals(a: float, b: float) -> bool:
    """Возвращает True, если a и b равны с точностью EPSILON."""
    return abs(a - b) < EPSILON


def float_less_or_equal(a: float, b: float) -> bool:
    """Возвращает True, если a <= b с учётом погрешности."""
    return a < b or float_equals(a, b)


# ============================================================================
# СУММЫ (для удобства)
# ============================================================================

def sum_weights(items: list[Item]) -> float:
    """Суммарный вес предметов."""
    return sum(it.weight for it in items)


def sum_values(items: list[Item]) -> float:
    """Суммарная стоимость предметов."""
    return sum(it.value for it in items)