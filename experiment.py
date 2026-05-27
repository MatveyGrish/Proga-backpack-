"""
experiment.py — логика проведения экспериментов.
"""

import os
import csv
from datetime import datetime

from models import Item, Solution, ExperimentResult, W
from generator import generate_items
from greedy import solve as greedy_solve
from bnb import solve as bnb_solve
from utils import float_equals


# ============================================================================
# КОНСТАНТЫ СОХРАНЕНИЯ
# ============================================================================

OUTPUT_DIR = "output"
MAX_HISTORY = 5


def _ensure_output_dir():
    """Создаёт папку output/, если её нет."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _cleanup_old_files(prefix: str):
    """Оставляет только MAX_HISTORY последних файлов с заданным префиксом."""
    files = [f for f in os.listdir(OUTPUT_DIR)
             if f.startswith(prefix) and f.endswith(".csv")]
    files.sort(reverse=True)
    for old_file in files[MAX_HISTORY:]:
        os.remove(os.path.join(OUTPUT_DIR, old_file))


def _dist_ru(dist: str) -> str:
    """Переводит uniform/normal в русское название."""
    return "Равномерное" if dist == "uniform" else "Нормальное"


# ============================================================================
# ИСПРАВЛЕНИЕ ПЕРЕПОЛНЕНИЯ ВЕСА
# ============================================================================

def fix_weight_overflow(sol: Solution) -> Solution:
    """Если из-за погрешности float64 суммарный вес > W, убираем последний предмет."""
    if sol.total_weight <= W:
        return sol
    if sol.items:
        last = sol.items[-1]
        sol.items = sol.items[:-1]
        sol.total_weight -= last.weight
        sol.total_value -= last.value
    return sol


# ============================================================================
# ОДИНОЧНЫЙ ЗАПУСК
# ============================================================================

def run_single(N: int, X: float, dist: str = "uniform", sigma: float = 0.3) -> dict:
    """Один запуск: генерирует данные, запускает оба алгоритма, сравнивает."""
    items = generate_items(N, X, dist, sigma)

    greedy_sol = greedy_solve(items)
    greedy_sol = fix_weight_overflow(greedy_sol)

    bnb_sol = bnb_solve(items)
    bnb_sol = fix_weight_overflow(bnb_sol)

    if bnb_sol.total_value > 0:
        error_percent = ((bnb_sol.total_value - greedy_sol.total_value)
                         / bnb_sol.total_value) * 100.0
        is_optimal = float_equals(greedy_sol.total_value, bnb_sol.total_value)
    else:
        error_percent = 0.0
        is_optimal = float_equals(greedy_sol.total_value, 0.0)

    result = {
        "items": items,
        "greedy_solution": greedy_sol,
        "bnb_solution": bnb_sol,
        "error_percent": error_percent,
        "is_optimal": is_optimal,
        "dist": dist,
        "N": N,
        "X": X,
    }

    _save_single_to_csv(result)
    return result


def _save_single_to_csv(result: dict):
    """Сохраняет одиночный запуск в читаемый CSV."""
    _ensure_output_dir()

    g = result["greedy_solution"]
    b = result["bnb_solution"]
    dist_ru_name = _dist_ru(result["dist"])

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(OUTPUT_DIR, f"single_{timestamp}.csv")

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ЗАДАЧА О РЮКЗАКЕ — ОДИНОЧНЫЙ ЗАПУСК"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow([])
        w.writerow(["Дата и время", timestamp])
        w.writerow(["Вместимость рюкзака (W)", "1.0"])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ПАРАМЕТРЫ ЗАПУСКА"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["Количество предметов (N)", result["N"]])
        w.writerow(["Верхняя граница стоимости (X)", result["X"]])
        w.writerow(["Тип распределения весов", dist_ru_name])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  РЕЗУЛЬТАТЫ АЛГОРИТМОВ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow([])

        w.writerow(["┌─ ЖАДНЫЙ АЛГОРИТМ (приближённый) ─────────"])
        w.writerow(["│ Суммарная стоимость", f"{g.total_value:.6f}"])
        w.writerow(["│ Суммарный вес", f"{g.total_weight:.6f}"])
        w.writerow(["│ Время работы (мс)", f"{g.elapsed_time:.4f}"])
        w.writerow(["│ Количество взятых предметов", len(g.items)])
        w.writerow(["└──────────────────────────────────────────"])
        w.writerow([])

        w.writerow(["┌─ МЕТОД ВЕТВЕЙ И ГРАНИЦ (точный) ─────────"])
        w.writerow(["│ Суммарная стоимость", f"{b.total_value:.6f}"])
        w.writerow(["│ Суммарный вес", f"{b.total_weight:.6f}"])
        w.writerow(["│ Время работы (мс)", f"{b.elapsed_time:.4f}"])
        w.writerow(["│ Исследовано узлов дерева", b.nodes_explored])
        w.writerow(["│ Количество взятых предметов", len(b.items)])
        w.writerow(["└──────────────────────────────────────────"])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  СРАВНЕНИЕ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["Погрешность жадного (%)", f"{result['error_percent']:.4f}"])
        w.writerow(["Оптимальное решение найдено?", "ДА ✅" if result["is_optimal"] else "НЕТ ❌"])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ВЫБРАННЫЕ ПРЕДМЕТЫ (оптимальный набор)"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["№", "Вес", "Стоимость", "Удельная стоимость"])
        for it in b.items:
            w.writerow([it.index, f"{it.weight:.6f}", f"{it.value:.6f}", f"{it.unit_value:.6f}"])
        w.writerow([])
        w.writerow(["ИТОГО", f"{b.total_weight:.6f}", f"{b.total_value:.6f}", ""])

    _cleanup_old_files("single")


# ============================================================================
# СЕРИЯ ЭКСПЕРИМЕНТОВ
# ============================================================================

def run_experiment(Ns: list[int], Xs: list[float],
                   dists: list[str], sigma: float = 0.3) -> list[ExperimentResult]:
    """Перебирает все комбинации N × X × dist."""
    results = []
    for dist in dists:
        for N in Ns:
            for X in Xs:
                items = generate_items(N, X, dist, sigma)

                g_sol = greedy_solve(items)
                g_sol = fix_weight_overflow(g_sol)

                b_sol = bnb_solve(items)
                b_sol = fix_weight_overflow(b_sol)

                if b_sol.total_value > 0:
                    error = ((b_sol.total_value - g_sol.total_value)
                             / b_sol.total_value) * 100.0
                    opt = float_equals(g_sol.total_value, b_sol.total_value)
                else:
                    error = 0.0
                    opt = float_equals(g_sol.total_value, 0.0)

                r = ExperimentResult()
                r.N = N
                r.X = X
                r.distribution = dist
                r.greedy_value = g_sol.total_value
                r.greedy_time_ms = g_sol.elapsed_time
                r.bnb_value = b_sol.total_value
                r.bnb_time_ms = b_sol.elapsed_time
                r.bnb_nodes = b_sol.nodes_explored
                r.error_percent = error
                r.is_optimal = opt
                results.append(r)

    _save_experiment_to_csv(results)
    return results


def _save_experiment_to_csv(results: list):
    """Сохраняет серию экспериментов в читаемый CSV."""
    _ensure_output_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(OUTPUT_DIR, f"experiment_{timestamp}.csv")

    errors = [r.error_percent for r in results]
    opt_count = sum(1 for r in results if r.is_optimal)
    mean_err = sum(errors) / len(errors)

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ЗАДАЧА О РЮКЗАКЕ — СЕРИЯ ЭКСПЕРИМЕНТОВ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow([])
        w.writerow(["Дата и время", timestamp])
        w.writerow(["Всего проведено тестов", len(results)])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  СВОДНАЯ СТАТИСТИКА"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["Средняя погрешность жадного (%)", f"{mean_err:.4f}"])
        w.writerow(["Максимальная погрешность (%)", f"{max(errors):.4f}"])
        w.writerow(["Доля оптимальных решений",
                     f"{opt_count}/{len(results)} ({100*opt_count/len(results):.1f}%)"])
        if mean_err < 1.0:
            w.writerow(["Вывод", "Жадный алгоритм работает очень хорошо."])
        elif mean_err < 5.0:
            w.writerow(["Вывод", "Жадный алгоритм даёт приемлемую точность."])
        else:
            w.writerow(["Вывод", "Жадный алгоритм заметно ошибается при большом X."])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ТАБЛИЦА ВСЕХ ЗАПУСКОВ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow([
            "N (предметов)", "X (макс. стоимость)", "Распределение весов",
            "Стоимость (жадный)", "Стоимость (BnB)",
            "Погрешность %", "Оптимально?",
            "Время жадного (мс)", "Время BnB (мс)", "Узлы BnB"
        ])

        for r in results:
            w.writerow([
                r.N, f"{r.X:.1f}", _dist_ru(r.distribution),
                f"{r.greedy_value:.6f}", f"{r.bnb_value:.6f}",
                f"{r.error_percent:.4f}",
                "Да" if r.is_optimal else "Нет",
                f"{r.greedy_time_ms:.4f}", f"{r.bnb_time_ms:.4f}",
                r.bnb_nodes
            ])

    _cleanup_old_files("experiment")


# ============================================================================
# АНАЛИЗ ВРЕМЕНИ
# ============================================================================

def run_time_analysis(Ns: list[int], X: float,
                      dist: str = "uniform", sigma: float = 0.3) -> list[dict]:
    """Замеряет время работы BnB для разных N."""
    data = []
    for N in Ns:
        items = generate_items(N, X, dist, sigma)

        g_sol = greedy_solve(items)
        g_sol = fix_weight_overflow(g_sol)

        b_sol = bnb_solve(items)
        b_sol = fix_weight_overflow(b_sol)

        data.append({
            "N": N,
            "bnb_time_ms": b_sol.elapsed_time,
            "bnb_nodes": b_sol.nodes_explored,
            "greedy_time_ms": g_sol.elapsed_time,
        })

    _save_time_to_csv(data, dist)
    return data


def _save_time_to_csv(data: list, dist: str):
    """Сохраняет анализ времени в читаемый CSV."""
    _ensure_output_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(OUTPUT_DIR, f"time_{timestamp}.csv")

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ЗАДАЧА О РЮКЗАКЕ — АНАЛИЗ ВРЕМЕНИ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow([])
        w.writerow(["Дата и время", timestamp])
        w.writerow(["Распределение весов", _dist_ru(dist)])
        w.writerow([])
        w.writerow(["Пояснение",
                     "BnB должен быть медленнее жадного, но быстрее полного перебора (2^N). "
                     "Отсечения сокращают число узлов."])
        w.writerow([])

        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["  ТАБЛИЦА ВРЕМЕНИ"])
        w.writerow(["═══════════════════════════════════════════"])
        w.writerow(["N (предметов)", "Время BnB (мс)", "Узлы BnB", "Время жадного (мс)"])

        for d in data:
            w.writerow([d["N"], f"{d['bnb_time_ms']:.4f}",
                        d["bnb_nodes"], f"{d['greedy_time_ms']:.4f}"])

    _cleanup_old_files("time")