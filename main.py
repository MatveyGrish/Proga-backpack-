"""
main.py — точка входа в программу.
Запускает графический интерфейс для задачи о рюкзаке.

Использование:
    python main.py
"""

import sys
import os

# Добавляем папку проекта в путь (на случай запуска из другого места)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import App
import tkinter as tk


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()