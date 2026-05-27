"""
generator.py — генерация случайных данных для задачи о рюкзаке.
"""

import random
from models import Item

# Чтобы каждый запуск давал разные случайные числа
random.seed()


# ============================================================================
# ГЕНЕРАЦИЯ ВЕСОВ
# ============================================================================

def generate_uniform_weights(N: int) -> list[float]:
    """
    N вещественных чисел, равномерно распределённых на интервале (0, 1).
    """
    weights = []
    for _ in range(N):
        w = random.random()
        while w == 0.0:
            w = random.random()
        weights.append(w)
    return weights


def generate_normal_weights(N: int, mu: float = 0.5, sigma: float = 0.3) -> list[float]:
    """
    N вещественных чисел из усечённого нормального распределения.
    mu = математическое ожидание (центр).
    sigma = стандартное отклонение (разброс).
    Значения за пределами (0, 1) отбрасываются.
    """
    weights = []
    while len(weights) < N:
        value = random.gauss(mu, sigma)
        if 0.0 < value < 1.0:
            weights.append(value)
    return weights


# ============================================================================
# ГЕНЕРАЦИЯ СТОИМОСТЕЙ
# ============================================================================

def generate_values(N: int, X: float) -> list[float]:
    """
    N стоимостей, равномерно распределённых на интервале (1, X).
    """
    values = []
    for _ in range(N):
        v = 1.0 + random.random() * (X - 1.0)
        while v <= 1.0:
            v = 1.0 + random.random() * (X - 1.0)
        values.append(v)
    return values


# ============================================================================
# ГЕНЕРАЦИЯ ПРЕДМЕТОВ (ИТОГОВАЯ ФУНКЦИЯ)
# ============================================================================

def generate_items(N: int, X: float, dist: str = "uniform", sigma: float = 0.3) -> list[Item]:
    """
    Создаёт список из N предметов со случайными весами и стоимостями.

    Параметры:
        N     — количество предметов.
        X     — верхняя граница стоимости: (1, X).
        dist  — "uniform" или "normal".
        sigma — стандартное отклонение для normal.

    Возвращает:
        Список Item с заполненными weight, value, unit_value.
    """
    if dist == "normal":
        weights = generate_normal_weights(N, 0.5, sigma)
    else:
        weights = generate_uniform_weights(N)

    values = generate_values(N, X)

    items = []
    for i in range(N):
        w = weights[i]
        v = values[i]
        items.append(Item(index=i, weight=w, value=v))

    return items