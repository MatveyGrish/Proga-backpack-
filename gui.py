"""
gui.py — графический интерфейс на Tkinter + matplotlib (тёмная тема).
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import numpy as np

from experiment import run_single, run_experiment, run_time_analysis, OUTPUT_DIR

# ============================================================================
# ЦВЕТОВАЯ СХЕМА (ТЁМНАЯ)
# ============================================================================
BG_MAIN = "#1e1e2e"
BG_PANEL = "#252536"
BG_CARD_GREEDY = "#3d2e1a"
BG_CARD_BNB = "#1a2d3d"
BG_GOOD = "#1a3d1a"
BG_BAD = "#3d1a1a"
BG_TABLE_HEADER = "#33334d"
BG_TABLE_ROW1 = "#2a2a3d"
BG_TABLE_ROW2 = "#222233"
FG_MAIN = "#cdd6f4"
FG_BRIGHT = "#ffffff"
FG_GREEDY = "#fab387"
FG_BNB = "#89b4fa"
FG_GREEN = "#a6e3a1"
FG_RED = "#f38ba8"
FG_MUTED = "#6c7086"
ACCENT = "#cba6f7"
INFO_BG = "#2a2a40"
INFO_FRAME_BG = "#1e1e2e"

# ============================================================================
# ТЕКСТЫ ПОДСКАЗОК (чистый русский, красиво оформлены)
# ============================================================================
INFO_MODE = """\


  🔬 ОДИНОЧНЫЙ ЗАПУСК
  Один тест с заданными параметрами.
  Показывает работу обоих алгоритмов
  на конкретном примере: какие предметы
  выбраны, сколько стоят, кто точнее.

  🧪 СЕРИЯ ЭКСПЕРИМЕНТОВ
  Перебирает все комбинации N, X
  и типов распределения. Строит графики
  погрешности и времени. Нужно, чтобы
  понять, когда жадный алгоритм ошибается.

  ⏱️ АНАЛИЗ ВРЕМЕНИ
  Замеряет скорость работы BnB при разных
  N. Показывает, что отсечения работают
  и число узлов гораздо меньше, чем 2^N.
"""

INFO_PARAMS = """\


  N — КОЛИЧЕСТВО ПРЕДМЕТОВ
  Сколько всего случайных предметов
  создаётся для теста. Чем больше N,
  тем сложнее задача и тем дольше
  работает точный метод (BnB).

  X — ВЕРХНЯЯ ГРАНИЦА СТОИМОСТИ
  Стоимости генерируются случайно
  от 1 до X. Чем больше разница между
  предметами по цене, тем чаще жадный
  алгоритм ошибается.

  РАСПРЕДЕЛЕНИЕ ВЕСОВ
  • Равномерное — веса от 0 до 1
    с одинаковой вероятностью.
  • Нормальное — веса集中在 области 0.5,
    крайние значения (0 и 1) редки.
    Сигма = 0.4 (номер группы 4 / 10).

  СИГМА (σ) — только для нормального
  распределения. Определяет разброс
  весов вокруг среднего значения 0.5.
"""

INFO_RESULTS = """\


  После нажатия кнопки «Запустить»
  здесь появляются:

  🟠 КАРТОЧКА ЖАДНОГО АЛГОРИТМА
  Стоимость, вес, время, количество
  взятых предметов.

  🔵 КАРТОЧКА МЕТОДА ВЕТВЕЙ И ГРАНИЦ
  То же самое + количество исследованных
  узлов дерева решений.

  ✅ / ⚠️ ВЕРДИКТ
  Зелёный — жадный нашёл оптимум.
  Красный — ошибся, показана погрешность.

  📋 ТАБЛИЦА ПРЕДМЕТОВ
  Полный список выбранных предметов
  с весами, стоимостями и удельной
  стоимостью каждого.
"""

INFO_GRAPHS = """\


  📈 СРАВНЕНИЕ
  Два столбца: стоимость, найденная
  жадным алгоритмом, и стоимость,
  найденная точным методом BnB.
  Чем ближе столбцы — тем лучше
  сработал жадный.

  📉 ПОГРЕШНОСТЬ
  Показывает, на сколько процентов
  ошибся жадный алгоритм.
  0% — идеальное совпадение с BnB.
  В серии экспериментов — график
  зависимости погрешности от N и X.

  🌳 ВРЕМЯ / УЗЛЫ
  Как быстро растёт время работы BnB
  и сколько узлов дерева он исследует.
  Красный пунктир — теоретический
  максимум (2^N). Зелёная линия —
  реальные узлы (намного меньше).
"""


def show_info_dialog(title: str, text: str):
    """Показывает красивое окошко с информацией."""
    dialog = tk.Toplevel()
    dialog.title(title)
    dialog.configure(bg=INFO_FRAME_BG)
    dialog.resizable(False, False)

    # Центрируем относительно родителя
    dialog.transient()
    dialog.grab_set()

    # Заголовок
    header = tk.Frame(dialog, bg=ACCENT, height=40)
    header.pack(fill=tk.X)
    tk.Label(header, text=title, bg=ACCENT, fg=BG_MAIN,
             font=("Arial", 12, "bold"), padx=15, pady=8).pack()

    # Текст — подбираем высоту окна под содержимое
    line_count = text.count("\n") + 1
    dialog_height = min(140 + line_count * 16, 520)

    text_frame = tk.Frame(dialog, bg=INFO_FRAME_BG, padx=15, pady=10)
    text_frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(text_frame, text=text, bg=INFO_FRAME_BG, fg=FG_MAIN,
             font=("Consolas", 10), justify=tk.LEFT, anchor=tk.NW).pack(fill=tk.BOTH, expand=True)

    # Кнопка закрытия — всегда одинаковая: фиолетовая, широкая, по центру
    btn_frame = tk.Frame(dialog, bg=INFO_FRAME_BG)
    btn_frame.pack(fill=tk.X, pady=(5, 15))

    close_btn = tk.Button(btn_frame, text="Понятно, закрыть", command=dialog.destroy,
                          bg=ACCENT, fg=BG_MAIN, font=("Arial", 10, "bold"),
                          activebackground="#b4a0ff", relief=tk.FLAT,
                          padx=30, pady=8, cursor="hand2")
    close_btn.pack()

    # Устанавливаем размер окна
    dialog.geometry(f"440x{dialog_height}")


# ============================================================================
# ГЛАВНОЕ ОКНО
# ============================================================================


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Задача о рюкзаке — Курсовая работа")
        self.root.geometry("1400x900")
        self.root.minsize(1000, 700)
        self.root.configure(bg=BG_MAIN)

        # Стиль ttk
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=BG_PANEL, foreground=FG_MAIN, fieldbackground=BG_MAIN)
        style.configure("TLabel", background=BG_PANEL, foreground=FG_MAIN)
        style.configure("TButton", background=ACCENT, foreground=BG_MAIN, font=("Arial", 10, "bold"))
        style.map("TButton", background=[("active", "#b4a0ff")])
        style.configure("TLabelframe", background=BG_PANEL, foreground=FG_BRIGHT)
        style.configure("TLabelframe.Label", background=BG_PANEL, foreground=FG_BRIGHT,
                        font=("Arial", 10, "bold"))
        style.configure("TRadiobutton", background=BG_PANEL, foreground=FG_MAIN)
        style.configure("TEntry", fieldbackground=BG_MAIN, foreground=FG_BRIGHT, insertcolor=FG_BRIGHT)
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_PANEL, foreground=FG_MAIN, padding=[15, 5])
        style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", BG_MAIN)])
        style.configure("TCombobox", fieldbackground=BG_MAIN, foreground=FG_BRIGHT, background=BG_MAIN)
        style.map("TCombobox", fieldbackground=[("readonly", BG_MAIN)], foreground=[("readonly", FG_BRIGHT)])

        # Переменные параметров
        self.mode_var = tk.StringVar(value="single")
        self.N_var = tk.StringVar(value="10")
        self.X_var = tk.StringVar(value="5")
        self.dist_var = tk.StringVar(value="Равномерное")
        self.sigma_var = tk.StringVar(value="0.4")
        self.Ns_var = tk.StringVar(value="10,20,30")
        self.Xs_var = tk.StringVar(value="2,5,10")
        self.dists_var = tk.StringVar(value="Равномерное, Нормальное")

        # Путь к проекту
        self.project_dir = os.path.dirname(os.path.abspath(__file__))

        # Последние результаты
        self.last_single_result = None
        self.last_experiment_results = None
        self.last_time_results = None

        self._build_ui()

    # ========================================================================
    # ПОСТРОЕНИЕ ИНТЕРФЕЙСА
    # ========================================================================

    def _build_ui(self):
        # Главный вертикальный контейнер
        main_outer = tk.Frame(self.root, bg=BG_MAIN)
        main_outer.pack(fill=tk.BOTH, expand=True)

        # --- Горизонтальный PanedWindow ---
        main_pw = ttk.PanedWindow(main_outer, orient=tk.HORIZONTAL)
        main_pw.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 0))

        # ---------- ЛЕВАЯ ПАНЕЛЬ ----------
        left_frame = tk.Frame(main_pw, bg=BG_MAIN, width=450)
        main_pw.add(left_frame, weight=0)

        left_pw = ttk.PanedWindow(left_frame, orient=tk.VERTICAL)
        left_pw.pack(fill=tk.BOTH, expand=True)

        # === ВЕРХ: УПРАВЛЕНИЕ ===
        top_frame = tk.Frame(left_pw, bg=BG_PANEL)
        left_pw.add(top_frame, weight=0)

        top_canvas = tk.Canvas(top_frame, bg=BG_PANEL, highlightthickness=0)
        top_scrollbar = ttk.Scrollbar(top_frame, orient=tk.VERTICAL, command=top_canvas.yview)
        top_inner = tk.Frame(top_canvas, bg=BG_PANEL)

        top_inner.bind("<Configure>", lambda e: top_canvas.configure(scrollregion=top_canvas.bbox("all")))
        top_canvas.create_window((0, 0), window=top_inner, anchor="nw")
        top_canvas.configure(yscrollcommand=top_scrollbar.set)

        top_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        top_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Выбор режима ---
        mode_outer = tk.Frame(top_inner, bg=BG_PANEL)
        mode_outer.pack(fill=tk.X, padx=10, pady=5)

        mode_frame = tk.LabelFrame(mode_outer, text="📋 Режим работы", bg=BG_PANEL, fg=FG_BRIGHT,
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        mode_frame.pack(fill=tk.X, side=tk.LEFT, expand=True)

        info_btn_mode = tk.Button(mode_outer, text="ℹ️", bg=BG_PANEL, fg=FG_MUTED,
                                  font=("Arial", 12), relief=tk.FLAT, bd=0, cursor="hand2",
                                  activebackground=BG_PANEL, activeforeground=FG_BRIGHT,
                                  command=lambda: show_info_dialog("Режимы работы", INFO_MODE))
        info_btn_mode.pack(side=tk.RIGHT, anchor=tk.N, padx=(0, 5), pady=(5, 0))

        for text, val in [("🔬 Одиночный запуск", "single"),
                          ("🧪 Серия экспериментов", "experiment"),
                          ("⏱️ Анализ времени", "time")]:
            rb = tk.Radiobutton(mode_frame, text=text, variable=self.mode_var, value=val,
                                command=self._on_mode_change, bg=BG_PANEL, fg=FG_MAIN,
                                selectcolor=BG_MAIN, activebackground=BG_PANEL,
                                activeforeground=FG_BRIGHT, font=("Arial", 10))
            rb.pack(anchor=tk.W, pady=3)

        # --- Параметры ---
        params_outer = tk.Frame(top_inner, bg=BG_PANEL)
        params_outer.pack(fill=tk.X, padx=10, pady=5)

        self.params_frame = tk.LabelFrame(params_outer, text="⚙️ Параметры", bg=BG_PANEL, fg=FG_BRIGHT,
                                          font=("Arial", 10, "bold"), padx=10, pady=10)
        self.params_frame.pack(fill=tk.X, side=tk.LEFT, expand=True)

        info_btn_params = tk.Button(params_outer, text="ℹ️", bg=BG_PANEL, fg=FG_MUTED,
                                    font=("Arial", 12), relief=tk.FLAT, bd=0, cursor="hand2",
                                    activebackground=BG_PANEL, activeforeground=FG_BRIGHT,
                                    command=lambda: show_info_dialog("Параметры", INFO_PARAMS))
        info_btn_params.pack(side=tk.RIGHT, anchor=tk.N, padx=(0, 5), pady=(5, 0))

                # --- Кнопки: Запустить + Открыть Output + Готово ---
        btn_row = tk.Frame(top_inner, bg=BG_PANEL)
        btn_row.pack(fill=tk.X, padx=10, pady=5)

        self.run_btn = tk.Button(btn_row, text="🚀 ЗАПУСТИТЬ", command=self._run,
                                 bg=ACCENT, fg=BG_MAIN, font=("Arial", 11, "bold"),
                                 activebackground="#b4a0ff", relief=tk.FLAT, padx=20, pady=6,
                                 cursor="hand2")
        self.run_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.open_output_btn = tk.Button(btn_row, text="📂 Открыть Output", command=self._open_output,
                                         bg=BG_TABLE_HEADER, fg=FG_BRIGHT, font=("Arial", 9),
                                         activebackground="#444466", relief=tk.FLAT, padx=14, pady=6,
                                         cursor="hand2")
        self.open_output_btn.pack(side=tk.LEFT, padx=(0, 12))

        # Готово — справа от кнопок
        self.progress_var = tk.StringVar(value="")
        tk.Label(btn_row, textvariable=self.progress_var, bg=BG_PANEL, fg=FG_GREEN,
                 font=("Arial", 9, "italic")).pack(side=tk.LEFT)

        # --- Кнопка инфо для результатов ---
        info_results_outer = tk.Frame(top_inner, bg=BG_PANEL)
        info_results_outer.pack(fill=tk.X, padx=10, pady=(0, 8))

        info_btn_results = tk.Button(info_results_outer, text="ℹ️", bg=BG_PANEL, fg=FG_MUTED,
                                     font=("Arial", 12), relief=tk.FLAT, bd=0, cursor="hand2",
                                     activebackground=BG_PANEL, activeforeground=FG_BRIGHT,
                                     command=lambda: show_info_dialog("Результаты", INFO_RESULTS))
        info_btn_results.pack(side=tk.LEFT, padx=(0, 5))

        tk.Label(info_results_outer, text="О результате", bg=BG_PANEL, fg=FG_MUTED,
                 font=("Arial", 8)).pack(side=tk.LEFT)
        
                        # === НИЗ: РЕЗУЛЬТАТЫ ===
        result_outer = tk.LabelFrame(left_pw, text="📊 Результаты",
                                     bg=BG_PANEL, fg=FG_BRIGHT,
                                     font=("Arial", 10, "bold"), padx=5, pady=5)
        left_pw.add(result_outer, weight=1)

        self.result_canvas = tk.Canvas(result_outer, bg=BG_PANEL, highlightthickness=0)
        self.result_scrollbar = ttk.Scrollbar(result_outer, orient=tk.VERTICAL, command=self.result_canvas.yview)

        self.result_inner = tk.Frame(self.result_canvas, bg=BG_PANEL)
        self.result_inner.bind("<Configure>",
                               lambda e: self.result_canvas.configure(scrollregion=self.result_canvas.bbox("all")))
        win_id = self.result_canvas.create_window((0, 0), window=self.result_inner,
                                                  anchor="nw", tags="result_window")

        def _on_canvas_configure(event):
            self.result_canvas.itemconfig("result_window", width=event.width)
        self.result_canvas.bind("<Configure>", _on_canvas_configure)

        self.result_canvas.configure(yscrollcommand=self.result_scrollbar.set)

        self.result_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def _on_mousewheel(event):
            self.result_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.result_canvas.bind("<Enter>", lambda e: self.result_canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.result_canvas.bind("<Leave>", lambda e: self.result_canvas.unbind_all("<MouseWheel>"))

        # ---------- ПРАВАЯ ПАНЕЛЬ (ГРАФИКИ) ----------
        right_frame = tk.Frame(main_pw, bg=BG_MAIN)
        main_pw.add(right_frame, weight=1)

        # Кнопка инфо для графиков
        graph_top = tk.Frame(right_frame, bg=BG_MAIN)
        graph_top.pack(fill=tk.X)
        info_btn_graph = tk.Button(graph_top, text="ℹ️  О графиках", bg=BG_PANEL, fg=FG_MUTED,
                                   font=("Arial", 9), relief=tk.FLAT, bd=0, cursor="hand2",
                                   activebackground=BG_PANEL, activeforeground=FG_BRIGHT,
                                   command=lambda: show_info_dialog("Графики", INFO_GRAPHS))
        info_btn_graph.pack(side=tk.RIGHT, padx=5, pady=3)

        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self._create_graph_tab("📈 Сравнение")
        self._create_graph_tab("📉 Погрешность")
        self._create_graph_tab("🌳 Время / Узлы")

        # ====================================================================
        # СТРОКА СТАТУСА ВНИЗУ
        # ====================================================================
        status_frame = tk.Frame(main_outer, bg=BG_TABLE_HEADER, height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=5, pady=(0, 5))
        status_frame.pack_propagate(False)

        self.status_var = tk.StringVar(value="Готов к работе | Выберите режим и нажмите «Запустить»")
        tk.Label(status_frame, textvariable=self.status_var, bg=BG_TABLE_HEADER, fg=FG_MAIN,
                 font=("Arial", 8), anchor=tk.W, padx=12).pack(fill=tk.BOTH, expand=True)

        self._on_mode_change()

    def _create_graph_tab(self, title: str):
        frame = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(frame, text=title)

        fig = Figure(figsize=(6, 4), dpi=100, facecolor=BG_MAIN)
        canvas_widget = FigureCanvasTkAgg(fig, master=frame)
        canvas_widget.draw()
        canvas_widget.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar = NavigationToolbar2Tk(canvas_widget, frame)
        toolbar.update()
        toolbar.configure(bg=BG_PANEL)

        if not hasattr(self, 'figures'):
            self.figures = {}
            self.canvases = {}
        self.figures[title] = fig
        self.canvases[title] = canvas_widget

    # ========================================================================
    # ОТКРЫТЬ ПАПКУ OUTPUT (исправлено!)
    # ========================================================================

    def _open_output(self):
        """Открывает папку output в проводнике Windows."""
        output_path = os.path.join(self.project_dir, OUTPUT_DIR)
        # Создаём папку, если её нет
        os.makedirs(output_path, exist_ok=True)

        # Преобразуем в абсолютный путь для надёжности
        output_path = os.path.abspath(output_path)

        try:
            if sys.platform == "win32":
                os.startfile(output_path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", output_path])
            else:
                subprocess.Popen(["xdg-open", output_path])
            self.status_var.set(f"Открыта папка: {output_path}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не могу открыть папку:\n{output_path}\n\n{e}")
            self.status_var.set("Ошибка при открытии папки output")

    # ========================================================================
    # СМЕНА РЕЖИМА
    # ========================================================================

    def _on_mode_change(self):
        for w in self.params_frame.winfo_children():
            w.destroy()

        mode = self.mode_var.get()
        if mode == "single":
            self._add_param("Количество предметов (N):", self.N_var, entry=True)
            self._add_param("Максимальная стоимость (X):", self.X_var, entry=True)
            self._add_param("Распределение весов:", self.dist_var, entry=False,
                           choices=["Равномерное", "Нормальное"])
            self._add_param("Сигма (σ):", self.sigma_var, entry=True, hint="только для нормального")
        elif mode == "experiment":
            self._add_param("Значения N (через запятую):", self.Ns_var, entry=True, hint="например: 10,20,30,50")
            self._add_param("Значения X (через запятую):", self.Xs_var, entry=True, hint="например: 2,5,10")
            self._add_param("Распределения:", self.dists_var, entry=False,
                           choices=["Равномерное, Нормальное",
                                    "Равномерное",
                                    "Нормальное"])
            self._add_param("Сигма (σ):", self.sigma_var, entry=True, hint="только для нормального")
        elif mode == "time":
            self._add_param("Значения N (через запятую):", self.Ns_var, entry=True, hint="например: 10,15,20,25")
            self._add_param("Максимальная стоимость (X):", self.X_var, entry=True)
            self._add_param("Распределение весов:", self.dist_var, entry=False,
                           choices=["Равномерное", "Нормальное"])
            self._add_param("Сигма (σ):", self.sigma_var, entry=True, hint="только для нормального")

    def _add_param(self, label: str, var: tk.StringVar, entry: bool = True,
                   choices: list = None, hint: str = ""):
        frame = tk.Frame(self.params_frame, bg=BG_PANEL)
        frame.pack(fill=tk.X, pady=4)
        tk.Label(frame, text=label, bg=BG_PANEL, fg=FG_MAIN, width=30, anchor=tk.W,
                 font=("Arial", 9)).pack(side=tk.LEFT)

        if choices:
            combo = ttk.Combobox(frame, textvariable=var, values=choices,
                                 state="readonly", width=28)
            combo.pack(side=tk.RIGHT)
            current = var.get()
            if not current or current not in choices:
                combo.set(choices[0])
                var.set(choices[0])
            else:
                combo.set(current)
            combo.bind("<<ComboboxSelected>>", lambda e, v=var, c=combo: self._on_combo_select(v, c))
        elif entry:
            entry_w = tk.Entry(frame, textvariable=var, width=22, bg=BG_MAIN, fg=FG_BRIGHT,
                              insertbackground=FG_BRIGHT, relief=tk.FLAT, font=("Consolas", 10))
            entry_w.pack(side=tk.RIGHT)

        if hint:
            tk.Label(self.params_frame, text=hint, bg=BG_PANEL, fg=FG_MUTED,
                     font=("Arial", 7)).pack(anchor=tk.E, padx=(0, 5))

    def _on_combo_select(self, var: tk.StringVar, combo: ttk.Combobox):
        selected = combo.get()
        var.set(selected)

    # ========================================================================
    # ЗАПУСК
    # ========================================================================

    def _run(self):
        mode = self.mode_var.get()
        self.run_btn.configure(state="disabled", text="⏳ Считаю...")
        self.progress_var.set("Идёт расчёт...")
        self.status_var.set("Выполняется расчёт...")
        self.root.update()

        try:
            if mode == "single":
                self._run_single()
            elif mode == "experiment":
                self._run_experiment()
            elif mode == "time":
                self._run_time()
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
            self.status_var.set("Ошибка ввода параметров")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            self.status_var.set("Ошибка выполнения")
        finally:
            self.run_btn.configure(state="normal", text="🚀 ЗАПУСТИТЬ")
            self.progress_var.set("✅ Готово")

    # ---------- SINGLE ----------

    def _run_single(self):
        N = int(self.N_var.get())
        X = float(self.X_var.get())
        dist = self._normalize_dist(self.dist_var.get())
        sigma = float(self.sigma_var.get())
        result = run_single(N, X, dist, sigma)
        self.last_single_result = result
        self.last_experiment_results = None
        self.last_time_results = None
        self._show_single_result(result)
        self._plot_single(result)
        self.status_var.set(f"Готово | Одиночный запуск: N={N}, X={X}, {self.dist_var.get()}")

    def _show_single_result(self, r: dict):
        for w in self.result_inner.winfo_children():
            w.destroy()

        g = r["greedy_solution"]
        b = r["bnb_solution"]
        dist_ru = "Равномерное" if r["dist"] == "uniform" else "Нормальное"
        is_opt = r["is_optimal"]

        tk.Label(self.result_inner, text=f"🎒 Одиночный запуск", bg=BG_PANEL, fg=FG_BRIGHT,
                 font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(5, 2))
        tk.Label(self.result_inner,
                 text=f"N = {r['N']}    |    X = {r['X']}    |    Распределение: {dist_ru}",
                 bg=BG_PANEL, fg=FG_MUTED, font=("Arial", 9)).pack(anchor=tk.W, pady=(0, 8))

        cards = tk.Frame(self.result_inner, bg=BG_PANEL)
        cards.pack(fill=tk.X, pady=5)

        # Жадный
        gc = tk.Frame(cards, bg=BG_CARD_GREEDY, bd=0)
        gc.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        tk.Label(gc, text="🟠 ЖАДНЫЙ АЛГОРИТМ", bg=BG_CARD_GREEDY, fg=FG_GREEDY,
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 2))
        tk.Label(gc, text="приближённый, быстрый, O(N log N)", bg=BG_CARD_GREEDY, fg=FG_MUTED,
                 font=("Arial", 7)).pack(anchor=tk.W, padx=10, pady=(0, 8))

        greedy_data = [
            ("💰 Стоимость:", f"{g.total_value:.4f}"),
            ("⚖️  Вес:", f"{g.total_weight:.4f}"),
            ("⏱️  Время:", f"{g.elapsed_time:.3f} мс"),
            ("📦 Предметов:", f"{len(g.items)} шт."),
        ]
        for label, val in greedy_data:
            line = tk.Frame(gc, bg=BG_CARD_GREEDY)
            line.pack(fill=tk.X, padx=10, pady=1)
            tk.Label(line, text=label, bg=BG_CARD_GREEDY, fg=FG_MUTED, width=14, anchor=tk.W,
                     font=("Consolas", 9)).pack(side=tk.LEFT)
            tk.Label(line, text=val, bg=BG_CARD_GREEDY, fg=FG_BRIGHT,
                     font=("Consolas", 10, "bold")).pack(side=tk.LEFT)
        tk.Frame(gc, bg=BG_CARD_GREEDY, height=10).pack()

        # BnB
        bc = tk.Frame(cards, bg=BG_CARD_BNB, bd=0)
        bc.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        tk.Label(bc, text="🔵 МЕТОД ВЕТВЕЙ И ГРАНИЦ", bg=BG_CARD_BNB, fg=FG_BNB,
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 2))
        tk.Label(bc, text="точный, оптимальный, O(2^N) худший случай", bg=BG_CARD_BNB, fg=FG_MUTED,
                 font=("Arial", 7)).pack(anchor=tk.W, padx=10, pady=(0, 8))

        bnb_data = [
            ("💰 Стоимость:", f"{b.total_value:.4f}"),
            ("⚖️  Вес:", f"{b.total_weight:.4f}"),
            ("⏱️  Время:", f"{b.elapsed_time:.3f} мс"),
            ("🌳 Узлов:", str(b.nodes_explored)),
            ("📦 Предметов:", f"{len(b.items)} шт."),
        ]
        for label, val in bnb_data:
            line = tk.Frame(bc, bg=BG_CARD_BNB)
            line.pack(fill=tk.X, padx=10, pady=1)
            tk.Label(line, text=label, bg=BG_CARD_BNB, fg=FG_MUTED, width=14, anchor=tk.W,
                     font=("Consolas", 9)).pack(side=tk.LEFT)
            tk.Label(line, text=val, bg=BG_CARD_BNB, fg=FG_BRIGHT,
                     font=("Consolas", 10, "bold")).pack(side=tk.LEFT)
        tk.Frame(bc, bg=BG_CARD_BNB, height=10).pack()

        # Вердикт
        v_bg = BG_GOOD if is_opt else BG_BAD
        v_fg = FG_GREEN if is_opt else FG_RED
        if is_opt:
            v_text = ("✅ ЖАДНЫЙ АЛГОРИТМ НАШЁЛ ОПТИМАЛЬНОЕ РЕШЕНИЕ!\n"
                      "Погрешность: 0.00% — жадный не ошибся.")
        else:
            v_text = (f"⚠️ ЖАДНЫЙ АЛГОРИТМ ОШИБСЯ\n"
                      f"Погрешность: {r['error_percent']:.2f}% — "
                      f"точный метод BnB даёт результат на {r['error_percent']:.2f}% лучше.")

        vf = tk.Frame(self.result_inner, bg=v_bg)
        vf.pack(fill=tk.X, pady=10)
        tk.Label(vf, text=v_text, bg=v_bg, fg=v_fg,
                 font=("Arial", 10, "bold"), justify=tk.LEFT).pack(padx=12, pady=12)

        # Таблица предметов
        if b.items:
            tk.Label(self.result_inner,
                     text=f"📋 Выбранные предметы (оптимальный набор, всего {len(b.items)} шт.):",
                     bg=BG_PANEL, fg=FG_BRIGHT, font=("Arial", 9, "bold")).pack(anchor=tk.W, pady=(10, 3))

            cols = [("№", 4), ("Вес", 10), ("Стоимость", 10), ("Уд. стоимость", 14)]
            tf = tk.Frame(self.result_inner, bg=BG_PANEL)
            tf.pack(fill=tk.X)

            for j, (text, w) in enumerate(cols):
                tk.Label(tf, text=text, bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                         font=("Consolas", 8, "bold"),
                         width=w, anchor=tk.CENTER).grid(row=0, column=j, sticky="nsew")

            max_show = min(len(b.items), 20)
            for i in range(max_show):
                it = b.items[i]
                bg_row = BG_TABLE_ROW1 if i % 2 == 0 else BG_TABLE_ROW2
                for j, val in enumerate([str(it.index), f"{it.weight:.4f}",
                                         f"{it.value:.4f}", f"{it.unit_value:.4f}"]):
                    tk.Label(tf, text=val, bg=bg_row, fg=FG_MAIN, font=("Consolas", 8),
                             width=[4, 10, 10, 14][j],
                             anchor=tk.CENTER).grid(row=i + 1, column=j, sticky="nsew")

            if len(b.items) > 20:
                tk.Label(tf, text=f"... и ещё {len(b.items) - 20} предметов",
                         bg=BG_PANEL, fg=FG_MUTED, font=("Arial", 8, "italic")).grid(
                         row=21, column=0, columnspan=4, sticky="nsew")

            # Итоговая строка
            total_row = max_show + 1
            tk.Label(tf, text="ИТОГО", bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                     font=("Consolas", 8, "bold"),
                     anchor=tk.CENTER).grid(row=total_row, column=0, sticky="nsew")
            tk.Label(tf, text=f"{b.total_weight:.4f}", bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                     font=("Consolas", 8, "bold"),
                     anchor=tk.CENTER).grid(row=total_row, column=1, sticky="nsew")
            tk.Label(tf, text=f"{b.total_value:.4f}", bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                     font=("Consolas", 8, "bold"),
                     anchor=tk.CENTER).grid(row=total_row, column=2, sticky="nsew")
            tk.Label(tf, text="", bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                     font=("Consolas", 8, "bold"),
                     anchor=tk.CENTER).grid(row=total_row, column=3, sticky="nsew")

    # ---------- EXPERIMENT ----------

    def _run_experiment(self):
        Ns = [int(x.strip()) for x in self.Ns_var.get().split(",") if x.strip()]
        Xs = [float(x.strip()) for x in self.Xs_var.get().split(",") if x.strip()]
        dists_raw = [d.strip() for d in self.dists_var.get().split(",") if d.strip()]
        dists = [self._normalize_dist(d) for d in dists_raw]
        sigma = float(self.sigma_var.get())
        if not Ns or not Xs or not dists:
            raise ValueError("Заполните все поля.")
        results = run_experiment(Ns, Xs, dists, sigma)
        self.last_experiment_results = results
        self.last_single_result = None
        self.last_time_results = None
        self._show_experiment_result(results)
        self._plot_experiment(results, Ns, Xs, dists)
        self.status_var.set(f"Готово | Серия экспериментов: {len(results)} тестов")

    def _show_experiment_result(self, results: list):
        for w in self.result_inner.winfo_children():
            w.destroy()

        errors = [r.error_percent for r in results]
        opt_count = sum(1 for r in results if r.is_optimal)
        total = len(results)
        mean_err = np.mean(errors)
        max_err = np.max(errors)

        tk.Label(self.result_inner, text=f"🧪 Серия экспериментов", bg=BG_PANEL, fg=FG_BRIGHT,
                 font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(5, 2))
        tk.Label(self.result_inner, text=f"Всего тестов: {total}", bg=BG_PANEL, fg=FG_MUTED,
                 font=("Arial", 9)).pack(anchor=tk.W, pady=(0, 8))

        # Сводка
        sf = tk.Frame(self.result_inner, bg=BG_TABLE_HEADER)
        sf.pack(fill=tk.X, pady=5)

        summary_lines = [
            f"📊 Средняя погрешность: {mean_err:.3f}%",
            f"📊 Максимальная погрешность: {max_err:.3f}%",
            f"✅ Оптимальных решений: {opt_count} из {total} ({100*opt_count/total:.1f}%)",
        ]
        if mean_err < 1.0:
            summary_lines.append("💡 Вывод: жадный алгоритм работает очень хорошо — погрешность менее 1%.")
        elif mean_err < 5.0:
            summary_lines.append("💡 Вывод: жадный алгоритм даёт приемлемую точность — погрешность до 5%.")
        else:
            summary_lines.append("💡 Вывод: жадный алгоритм заметно ошибается при большом разбросе цен (X).")

        for txt in summary_lines:
            tk.Label(sf, text=txt, bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                     font=("Consolas", 9)).pack(anchor=tk.W, padx=10, pady=1)

        # Таблица
        tk.Label(self.result_inner, text="Подробная таблица всех запусков:", bg=BG_PANEL, fg=FG_BRIGHT,
                 font=("Arial", 9, "bold")).pack(anchor=tk.W, pady=(12, 3))

        cols = [("N", 5), ("X", 4), ("Распределение", 12), ("Жадный", 10),
                ("BnB", 10), ("Ошибка %", 8), ("Опт.", 5)]
        tf = tk.Frame(self.result_inner, bg=BG_PANEL)
        tf.pack(fill=tk.X)

        for j, (text, w) in enumerate(cols):
            tk.Label(tf, text=text, bg=BG_TABLE_HEADER, fg=FG_BRIGHT, font=("Consolas", 7, "bold"),
                     width=w, anchor=tk.CENTER).grid(row=0, column=j, sticky="nsew")

        for i, r in enumerate(results):
            bg_row = BG_TABLE_ROW1 if i % 2 == 0 else BG_TABLE_ROW2
            dist_s = "Равномерное" if r.distribution == "uniform" else "Нормальное"
            row_data = [str(r.N), f"{r.X:.0f}", dist_s, f"{r.greedy_value:.4f}",
                        f"{r.bnb_value:.4f}", f"{r.error_percent:.2f}",
                        "Да" if r.is_optimal else "Нет"]
            for j, val in enumerate(row_data):
                tk.Label(tf, text=val, bg=bg_row, fg=FG_MAIN, font=("Consolas", 7),
                         width=[5, 4, 12, 10, 10, 8, 5][j],
                         anchor=tk.CENTER).grid(row=i + 1, column=j, sticky="nsew")

    # ---------- TIME ----------

    def _run_time(self):
        Ns = [int(x.strip()) for x in self.Ns_var.get().split(",") if x.strip()]
        X = float(self.X_var.get())
        dist = self._normalize_dist(self.dist_var.get())
        sigma = float(self.sigma_var.get())
        if not Ns:
            raise ValueError("Введите список N.")
        data = run_time_analysis(Ns, X, dist, sigma)
        self.last_time_results = data
        self.last_single_result = None
        self.last_experiment_results = None
        self._show_time_result(data, dist)
        self._plot_time(data, dist)
        self.status_var.set(f"Готово | Анализ времени: N от {Ns[0]} до {Ns[-1]}")

    def _show_time_result(self, data: list, dist: str):
        for w in self.result_inner.winfo_children():
            w.destroy()

        dist_ru = "Равномерное" if dist == "uniform" else "Нормальное"
        tk.Label(self.result_inner, text=f"⏱️ Анализ времени", bg=BG_PANEL, fg=FG_BRIGHT,
                 font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(5, 2))
        tk.Label(self.result_inner, text=f"Распределение весов: {dist_ru}", bg=BG_PANEL, fg=FG_MUTED,
                 font=("Arial", 9)).pack(anchor=tk.W, pady=(0, 8))

        # Пояснение
        info_frame = tk.Frame(self.result_inner, bg=BG_TABLE_HEADER)
        info_frame.pack(fill=tk.X, pady=(0, 8))
        tk.Label(info_frame,
                 text="💡 Метод ветвей и границ (BnB) работает медленнее жадного, "
                      "но значительно быстрее полного перебора (2^N вариантов). "
                      "Отсечения по верхней границе реально сокращают число исследуемых узлов.",
                 bg=BG_TABLE_HEADER, fg=FG_MUTED, font=("Arial", 8),
                 wraplength=380, justify=tk.LEFT).pack(padx=10, pady=8)

        cols = [("N", 6), ("Время BnB (мс)", 14), ("Узлы BnB", 12), ("Время жадного (мс)", 16)]
        tf = tk.Frame(self.result_inner, bg=BG_PANEL)
        tf.pack(fill=tk.X)

        for j, (text, w) in enumerate(cols):
            tk.Label(tf, text=text, bg=BG_TABLE_HEADER, fg=FG_BRIGHT, font=("Consolas", 8, "bold"),
                     width=w, anchor=tk.CENTER).grid(row=0, column=j, sticky="nsew")

        for i, d in enumerate(data):
            bg_row = BG_TABLE_ROW1 if i % 2 == 0 else BG_TABLE_ROW2
            for j, val in enumerate([str(d["N"]), f"{d['bnb_time_ms']:.3f}",
                                     str(d["bnb_nodes"]), f"{d['greedy_time_ms']:.3f}"]):
                tk.Label(tf, text=val, bg=bg_row, fg=FG_MAIN, font=("Consolas", 8),
                         width=[6, 14, 12, 16][j],
                         anchor=tk.CENTER).grid(row=i + 1, column=j, sticky="nsew")

        if len(data) >= 2:
            last = data[-1]
            prev = data[-2]
            if prev["bnb_time_ms"] > 0:
                ratio = last["bnb_time_ms"] / prev["bnb_time_ms"]
                n_ratio = last["N"] / prev["N"]
                if ratio > 0 and n_ratio > 1:
                    order = np.log2(ratio) / np.log2(n_ratio)
                    tk.Label(self.result_inner,
                             text=f"📐 Эмпирическая сложность ≈ O(N^{order:.1f})",
                             bg=BG_TABLE_HEADER, fg=FG_BRIGHT,
                             font=("Consolas", 9, "bold")).pack(fill=tk.X, pady=8, padx=5)

    # ========================================================================
    # НОРМАЛИЗАЦИЯ РАСПРЕДЕЛЕНИЯ
    # ========================================================================

    def _normalize_dist(self, s: str) -> str:
        s = s.strip().lower()
        if "равномер" in s:
            return "uniform"
        if "нормаль" in s:
            return "normal"
        return "uniform"

    # ========================================================================
    # ГРАФИКИ
    # ========================================================================

    def _clear_figure(self, title: str):
        self.figures[title].clear()

    def _draw(self, title: str):
        self.canvases[title].draw()

    def _plot_single(self, r: dict):
        items = r["items"]
        g = r["greedy_solution"]
        b = r["bnb_solution"]
        dist_ru = "Равномерное" if r["dist"] == "uniform" else "Нормальное"

        self._clear_figure("📈 Сравнение")
        fig = self.figures["📈 Сравнение"]
        fig.set_facecolor(BG_MAIN)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_MAIN)
        ax.tick_params(colors=FG_MAIN)
        ax.xaxis.label.set_color(FG_MAIN)
        ax.yaxis.label.set_color(FG_MAIN)
        ax.title.set_color(FG_BRIGHT)
        ax.spines["bottom"].set_color(FG_MUTED)
        ax.spines["left"].set_color(FG_MUTED)

        methods = ["Жадный", "BnB (точный)"]
        values = [g.total_value, b.total_value]
        colors = ["#fab387", "#89b4fa"]
        bars = ax.bar(methods, values, color=colors, edgecolor=FG_MUTED, linewidth=1, width=0.45)
        for i, val in enumerate(values):
            ax.text(i, val + max(values) * 0.02, f"{val:.4f}", ha="center", color=FG_BRIGHT, fontweight="bold")
            ax.text(i, val - max(values) * 0.12,
                    f"{g.elapsed_time:.3f} мс" if i == 0 else f"{b.elapsed_time:.3f} мс",
                    ha="center", color=BG_MAIN, fontsize=9)
        info = (f"Погрешность: {r['error_percent']:.2f}%\n"
                f"Оптимально: {'Да' if r['is_optimal'] else 'Нет'}")
        ax.text(0.5, max(values) * 0.45, info, ha="center", fontsize=10, color=FG_BRIGHT,
                bbox=dict(boxstyle="round", facecolor=BG_PANEL, alpha=0.9),
                transform=ax.get_xaxis_transform())
        ax.set_ylabel("Суммарная стоимость")
        ax.set_title(f"Сравнение алгоритмов (N={r['N']}, {dist_ru} распр.)")
        ax.grid(axis="y", alpha=0.2, color=FG_MUTED)
        fig.tight_layout()
        self._draw("📈 Сравнение")

        self._clear_figure("📉 Погрешность")
        fig2 = self.figures["📉 Погрешность"]
        fig2.set_facecolor(BG_MAIN)
        ax2 = fig2.add_subplot(111)
        ax2.set_facecolor(BG_MAIN)
        ax2.tick_params(colors=FG_MAIN)
        ax2.xaxis.label.set_color(FG_MAIN)
        ax2.yaxis.label.set_color(FG_MAIN)
        ax2.title.set_color(FG_BRIGHT)
        ax2.spines["bottom"].set_color(FG_MUTED)
        ax2.spines["left"].set_color(FG_MUTED)
        bar_color = FG_GREEN if r["is_optimal"] else FG_RED
        ax2.bar(["Погрешность"], [r["error_percent"]], color=bar_color, edgecolor=FG_MUTED)
        ax2.set_ylabel("%")
        ax2.set_title(f"Погрешность жадного: {r['error_percent']:.4f}%")
        ax2.grid(axis="y", alpha=0.2, color=FG_MUTED)
        fig2.tight_layout()
        self._draw("📉 Погрешность")

        self._clear_figure("🌳 Время / Узлы")
        fig3 = self.figures["🌳 Время / Узлы"]
        fig3.set_facecolor(BG_MAIN)
        ax3 = fig3.add_subplot(111)
        ax3.set_facecolor(BG_MAIN)
        ax3.tick_params(colors=FG_MAIN)
        ax3.xaxis.label.set_color(FG_MAIN)
        ax3.yaxis.label.set_color(FG_MAIN)
        ax3.title.set_color(FG_BRIGHT)
        ax3.spines["bottom"].set_color(FG_MUTED)
        ax3.spines["left"].set_color(FG_MUTED)

        weights = [it.weight for it in items]
        values = [it.value for it in items]
        g_idx = {it.index for it in g.items}
        b_idx = {it.index for it in b.items}
        used = set()

        for i, (w, v) in enumerate(zip(weights, values)):
            idx = items[i].index
            if idx in b_idx and idx in g_idx:
                c, m, s, lbl = "#cba6f7", "D", 80, "Оба алгоритма"
            elif idx in b_idx:
                c, m, s, lbl = "#89b4fa", "s", 80, "Только BnB"
            elif idx in g_idx:
                c, m, s, lbl = "#fab387", "o", 80, "Только жадный"
            else:
                c, m, s, lbl = FG_MUTED, ".", 30, "Не выбрано"
            ul = lbl if lbl not in used else ""
            used.add(lbl)
            ax3.scatter(w, v, c=c, marker=m, s=s, edgecolors=BG_MAIN, linewidths=0.3, label=ul)
        ax3.legend(fontsize=7, facecolor=BG_PANEL, labelcolor=FG_MAIN)
        ax3.set_xlabel("Вес")
        ax3.set_ylabel("Стоимость")
        ax3.set_title(f"Все предметы (N={r['N']}, {dist_ru} распр.)")
        ax3.grid(alpha=0.2, color=FG_MUTED)
        fig3.tight_layout()
        self._draw("🌳 Время / Узлы")

    def _plot_experiment(self, results: list, Ns: list[int], Xs: list[float], dists: list[str]):
        dist_names_ru = {"uniform": "Равномерное", "normal": "Нормальное"}

        self._clear_figure("📉 Погрешность")
        fig = self.figures["📉 Погрешность"]
        fig.set_facecolor(BG_MAIN)
        n_dists = len(dists)
        for idx, dist in enumerate(dists):
            ax = fig.add_subplot(1, n_dists, idx + 1)
            ax.set_facecolor(BG_MAIN)
            ax.tick_params(colors=FG_MAIN)
            ax.xaxis.label.set_color(FG_MAIN)
            ax.yaxis.label.set_color(FG_MAIN)
            ax.title.set_color(FG_BRIGHT)
            ax.spines["bottom"].set_color(FG_MUTED)
            ax.spines["left"].set_color(FG_MUTED)
            for x_val in Xs:
                x_data = sorted([r for r in results if r.distribution == dist and r.X == x_val],
                                key=lambda r: r.N)
                ax.plot([r.N for r in x_data], [r.error_percent for r in x_data],
                        marker="o", label=f"X={x_val:.0f}", markersize=5)
            ax.set_xlabel("Количество предметов (N)")
            ax.set_ylabel("Погрешность (%)")
            ax.set_title(dist_names_ru.get(dist, dist))
            ax.legend(fontsize=7, facecolor=BG_PANEL, labelcolor=FG_MAIN)
            ax.grid(alpha=0.2, color=FG_MUTED)
        fig.suptitle("Погрешность жадного алгоритма", color=FG_BRIGHT, fontweight="bold")
        fig.tight_layout()
        self._draw("📉 Погрешность")

        self._clear_figure("📈 Сравнение")
        fig2 = self.figures["📈 Сравнение"]
        fig2.set_facecolor(BG_MAIN)
        for idx, dist in enumerate(dists):
            ax = fig2.add_subplot(1, n_dists, idx + 1)
            ax.set_facecolor(BG_MAIN)
            ax.tick_params(colors=FG_MAIN)
            ax.xaxis.label.set_color(FG_MAIN)
            ax.yaxis.label.set_color(FG_MAIN)
            ax.title.set_color(FG_BRIGHT)
            ax.spines["bottom"].set_color(FG_MUTED)
            ax.spines["left"].set_color(FG_MUTED)
            d_dist = sorted([r for r in results if r.distribution == dist and r.X == Xs[0]],
                            key=lambda r: r.N)
            ns = [r.N for r in d_dist]
            ax.plot(ns, [r.greedy_time_ms for r in d_dist], marker="s",
                    label="Жадный", color="#fab387")
            ax.plot(ns, [r.bnb_time_ms for r in d_dist], marker="^",
                    label="BnB (точный)", color="#89b4fa")
            ax.set_xlabel("Количество предметов (N)")
            ax.set_ylabel("Время (мс)")
            ax.set_title(dist_names_ru.get(dist, dist))
            ax.legend(fontsize=7, facecolor=BG_PANEL, labelcolor=FG_MAIN)
            ax.grid(alpha=0.2, color=FG_MUTED)
            ax.set_yscale("log")
        fig2.suptitle("Время выполнения алгоритмов", color=FG_BRIGHT, fontweight="bold")
        fig2.tight_layout()
        self._draw("📈 Сравнение")

        self._clear_figure("🌳 Время / Узлы")
        fig3 = self.figures["🌳 Время / Узлы"]
        fig3.set_facecolor(BG_MAIN)
        ax = fig3.add_subplot(111)
        ax.set_facecolor(BG_MAIN)
        ax.tick_params(colors=FG_MAIN)
        ax.xaxis.label.set_color(FG_MAIN)
        ax.yaxis.label.set_color(FG_MAIN)
        ax.title.set_color(FG_BRIGHT)
        ax.spines["bottom"].set_color(FG_MUTED)
        ax.spines["left"].set_color(FG_MUTED)
        for dist in dists:
            d_dist = sorted([r for r in results if r.distribution == dist and r.X == Xs[0]],
                            key=lambda r: r.N)
            ax.plot([r.N for r in d_dist], [r.bnb_nodes for r in d_dist],
                    marker="D", label=dist_names_ru.get(dist, dist))
        ax.set_xlabel("Количество предметов (N)")
        ax.set_ylabel("Исследовано узлов")
        ax.set_title("Количество узлов дерева (BnB)")
        ax.legend(facecolor=BG_PANEL, labelcolor=FG_MAIN)
        ax.grid(alpha=0.2, color=FG_MUTED)
        ax.set_yscale("log")
        fig3.tight_layout()
        self._draw("🌳 Время / Узлы")

    def _plot_time(self, data: list, dist: str):
        dist_ru = "Равномерное" if dist == "uniform" else "Нормальное"
        ns = [d["N"] for d in data]

        self._clear_figure("📈 Сравнение")
        fig = self.figures["📈 Сравнение"]
        fig.set_facecolor(BG_MAIN)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_MAIN)
        ax.tick_params(colors=FG_MAIN)
        ax.xaxis.label.set_color(FG_MAIN)
        ax.yaxis.label.set_color(FG_MAIN)
        ax.title.set_color(FG_BRIGHT)
        ax.spines["bottom"].set_color(FG_MUTED)
        ax.spines["left"].set_color(FG_MUTED)
        ax.plot(ns, [d["bnb_time_ms"] for d in data], marker="^",
                label="BnB (точный метод)", color="#89b4fa")
        ax.plot(ns, [d["greedy_time_ms"] for d in data], marker="s",
                label="Жадный алгоритм", color="#fab387")
        ax.set_xlabel("Количество предметов (N)")
        ax.set_ylabel("Время (мс)")
        ax.set_title(f"Время выполнения ({dist_ru} распр.)")
        ax.legend(facecolor=BG_PANEL, labelcolor=FG_MAIN)
        ax.grid(alpha=0.2, color=FG_MUTED)
        ax.set_yscale("log")
        fig.tight_layout()
        self._draw("📈 Сравнение")

        self._clear_figure("🌳 Время / Узлы")
        fig2 = self.figures["🌳 Время / Узлы"]
        fig2.set_facecolor(BG_MAIN)
        ax2 = fig2.add_subplot(111)
        ax2.set_facecolor(BG_MAIN)
        ax2.tick_params(colors=FG_MAIN)
        ax2.xaxis.label.set_color(FG_MAIN)
        ax2.yaxis.label.set_color(FG_MAIN)
        ax2.title.set_color(FG_BRIGHT)
        ax2.spines["bottom"].set_color(FG_MUTED)
        ax2.spines["left"].set_color(FG_MUTED)
        ax2.plot(ns, [d["bnb_nodes"] for d in data], marker="D",
                color="#a6e3a1", label="Реальные узлы BnB")
        ax2.plot(ns, [2**n for n in ns], "--", color="#f38ba8",
                alpha=0.6, label=r"Теоретический максимум 2^N (полный перебор)")
        ax2.set_xlabel("Количество предметов (N)")
        ax2.set_ylabel("Количество")
        ax2.set_title("Узлы BnB против полного перебора")
        ax2.legend(facecolor=BG_PANEL, labelcolor=FG_MAIN, fontsize=8)
        ax2.grid(alpha=0.2, color=FG_MUTED)
        ax2.set_yscale("log")
        fig2.tight_layout()
        self._draw("🌳 Время / Узлы")

        self._clear_figure("📉 Погрешность")
        fig3 = self.figures["📉 Погрешность"]
        fig3.set_facecolor(BG_MAIN)
        ax3 = fig3.add_subplot(111)
        ax3.set_facecolor(BG_MAIN)
        ax3.text(0.5, 0.5, "Нет данных о погрешности\n(режим анализа времени)",
                 ha="center", va="center", fontsize=12, color=FG_MUTED, transform=ax3.transAxes)
        ax3.set_title("Погрешность", color=FG_BRIGHT)
        fig3.tight_layout()
        self._draw("📉 Погрешность")


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))