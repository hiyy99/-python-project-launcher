import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
import os
import json
import subprocess
import threading
import requests
from ui.styles import THEMES
from launcher_modules.detector import detect_project_type
from launcher_modules.config_manager import ConfigManager
from pathlib import Path

# ------------------------------- #
# Инициализация
# ------------------------------- #
config = ConfigManager()

class SmartBotLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartBot Launcher v2.0")

        # Загружаем настройки окна
        win_cfg = config.get("window", {})
        width = win_cfg.get("width", 1200)
        height = win_cfg.get("height", 800)
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(1000, 700)

        self.selected_path = config.get("last_project", "")
        self.current_theme = config.get("theme", "dark")
        self.running_processes = []

        self.setup_ui()
        self.apply_theme(self.current_theme)

        # Загружаем последний проект
        if self.selected_path and os.path.exists(self.selected_path):
            self.path_label.config(text=f"Проект: {self.selected_path}")
            self.log(f"✅ Загружен проект: {self.selected_path}")

        # Привязываем сохранение при закрытии
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_ui(self):
        """Создание интерфейса"""
        # Кастомный заголовок
        self.create_titlebar()

        # Главный контейнер
        main_container = tk.Frame(self.root, bg="#1e1e1e")
        main_container.pack(fill="both", expand=True)

        # Боковая панель
        self.create_sidebar(main_container)

        # Вкладки
        self.create_tabs(main_container)

    def create_titlebar(self):
        """Создание кастомного заголовка"""
        titlebar = tk.Frame(self.root, bg="#0f0f0f", height=35)
        titlebar.pack(fill="x", side="top")
        titlebar.pack_propagate(False)

        title_label = tk.Label(titlebar, text="🚀 SmartBot Launcher v2.0",
                              bg="#0f0f0f", fg="#00ffcc",
                              font=("Segoe UI", 12, "bold"))
        title_label.pack(side="left", padx=10, pady=5)

        # Кнопки управления
        tk.Button(titlebar, text="✖", bg="#0f0f0f", fg="red", bd=0,
                 command=self.on_close, font=("Segoe UI", 12)).pack(side="right", padx=5)
        tk.Button(titlebar, text="⬜", bg="#0f0f0f", fg="white", bd=0,
                 command=self.toggle_maximize, font=("Segoe UI", 10)).pack(side="right", padx=5)
        tk.Button(titlebar, text="🗕", bg="#0f0f0f", fg="white", bd=0,
                 command=self.root.iconify, font=("Segoe UI", 12)).pack(side="right", padx=5)

        # Перетаскивание окна
        titlebar.bind("<ButtonPress-1>", self.start_move)
        titlebar.bind("<B1-Motion>", self.do_move)
        title_label.bind("<ButtonPress-1>", self.start_move)
        title_label.bind("<B1-Motion>", self.do_move)

        self.titlebar = titlebar

    def create_sidebar(self, parent):
        """Боковая панель с недавними проектами"""
        sidebar = tk.Frame(parent, bg="#1e1e1e", width=250)
        sidebar.pack(side="left", fill="y", padx=5, pady=5)
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Недавние проекты", bg="#1e1e1e", fg="#00ffcc",
                font=("Segoe UI", 11, "bold")).pack(pady=10)

        # Список недавних проектов
        recent_frame = tk.Frame(sidebar, bg="#1e1e1e")
        recent_frame.pack(fill="both", expand=True, padx=5)

        self.recent_listbox = tk.Listbox(recent_frame, bg="#121212", fg="#e0e0e0",
                                         font=("Segoe UI", 9), bd=0, selectmode=tk.SINGLE)
        self.recent_listbox.pack(fill="both", expand=True)
        self.recent_listbox.bind("<Double-Button-1>", self.load_recent_project)

        # Обновляем список
        self.update_recent_projects()

        # Кнопка выбора проекта
        tk.Button(sidebar, text="📂 Выбрать проект", command=self.choose_project,
                 bg="#2d2d2d", fg="white", font=("Segoe UI", 10)).pack(pady=10, fill="x", padx=5)

        self.sidebar = sidebar

    def create_tabs(self, parent):
        """Создание системы вкладок"""
        tab_container = tk.Frame(parent, bg="#1e1e1e")
        tab_container.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        # Используем ttk.Notebook для вкладок
        style = ttk.Style()
        style.theme_use('default')

        self.notebook = ttk.Notebook(tab_container)
        self.notebook.pack(fill="both", expand=True)

        # Вкладки
        self.create_project_tab()
        self.create_code_tab()
        self.create_tools_tab()
        self.create_settings_tab()
        self.create_logs_tab()

    def create_project_tab(self):
        """Вкладка: Проект"""
        tab = tk.Frame(self.notebook, bg="#1e1e1e")
        self.notebook.add(tab, text="📁 Проект")

        # Путь к проекту
        tk.Label(tab, text="Путь к проекту:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=10, pady=5)
        self.path_label = tk.Label(tab, text="Проект: [не выбран]", bg="#1e1e1e", fg="#00ffcc",
                                   font=("Segoe UI", 10))
        self.path_label.pack(anchor="w", padx=10, pady=5)

        # Информация о проекте
        info_frame = tk.LabelFrame(tab, text="Информация", bg="#1e1e1e", fg="white")
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.project_info = tk.Text(info_frame, bg="#121212", fg="#e0e0e0", height=15,
                                    font=("Consolas", 10), state="disabled")
        self.project_info.pack(fill="both", expand=True, padx=5, pady=5)

        # Кнопки действий
        btn_frame = tk.Frame(tab, bg="#1e1e1e")
        btn_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(btn_frame, text="🔍 Определить тип", command=self.detect_project,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="📦 Установить зависимости", command=self.install_requirements,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="🚀 Запустить", command=self.run_bot,
                 bg="#007acc", fg="white").pack(side="right", padx=5)

        self.project_tab = tab

    def create_code_tab(self):
        """Вкладка: Код"""
        tab = tk.Frame(self.notebook, bg="#1e1e1e")
        self.notebook.add(tab, text="💻 Код")

        tk.Label(tab, text="Вставьте код:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=10, pady=5)

        self.code_text = tk.Text(tab, bg="#121212", fg="#e0e0e0", insertbackground="white",
                                font=("Consolas", 11), height=20)
        self.code_text.pack(fill="both", expand=True, padx=10, pady=5)

        # Кнопки
        btn_frame = tk.Frame(tab, bg="#1e1e1e")
        btn_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(btn_frame, text="💾 Умная вставка", command=self.insert_code,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="🧹 Очистить", command=lambda: self.code_text.delete("1.0", "end"),
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="📋 Вставить из буфера", command=self.paste_from_clipboard,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)

        self.code_tab = tab

    def create_tools_tab(self):
        """Вкладка: Инструменты"""
        tab = tk.Frame(self.notebook, bg="#1e1e1e")
        self.notebook.add(tab, text="🛠 Инструменты")

        # Git
        git_frame = tk.LabelFrame(tab, text="Git", bg="#1e1e1e", fg="white")
        git_frame.pack(fill="x", padx=10, pady=10)

        git_btn_frame = tk.Frame(git_frame, bg="#1e1e1e")
        git_btn_frame.pack(fill="x", padx=5, pady=5)

        tk.Button(git_btn_frame, text="📊 Git Status", command=self.git_status,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(git_btn_frame, text="💾 Git Commit", command=self.git_commit,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(git_btn_frame, text="🔼 Git Push", command=self.git_push,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)

        # Токен Telegram
        token_frame = tk.LabelFrame(tab, text="Telegram", bg="#1e1e1e", fg="white")
        token_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(token_frame, text="Токен бота:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=5, pady=5)

        token_entry_frame = tk.Frame(token_frame, bg="#1e1e1e")
        token_entry_frame.pack(fill="x", padx=5, pady=5)

        self.token_entry = tk.Entry(token_entry_frame, bg="#121212", fg="#e0e0e0",
                                    insertbackground="white", font=("Consolas", 11))
        self.token_entry.pack(side="left", fill="x", expand=True, padx=5)

        tk.Button(token_entry_frame, text="💾 Сохранить", command=self.save_token,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)
        tk.Button(token_entry_frame, text="🔍 Проверить", command=self.check_token,
                 bg="#2d2d2d", fg="white").pack(side="left", padx=5)

        # Процессы
        proc_frame = tk.LabelFrame(tab, text="Запущенные процессы", bg="#1e1e1e", fg="white")
        proc_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.process_listbox = tk.Listbox(proc_frame, bg="#121212", fg="#e0e0e0", height=8)
        self.process_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        tk.Button(proc_frame, text="🛑 Остановить процесс", command=self.kill_process,
                 bg="#cc0000", fg="white").pack(pady=5)

        self.tools_tab = tab

    def create_settings_tab(self):
        """Вкладка: Настройки"""
        tab = tk.Frame(self.notebook, bg="#1e1e1e")
        self.notebook.add(tab, text="⚙️ Настройки")

        # Выбор темы
        theme_frame = tk.LabelFrame(tab, text="Тема оформления", bg="#1e1e1e", fg="white")
        theme_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(theme_frame, text="Выберите тему:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=5, pady=5)

        themes = list(THEMES.keys())
        self.theme_var = tk.StringVar(value=self.current_theme)

        for theme in themes:
            tk.Radiobutton(theme_frame, text=theme.capitalize(), variable=self.theme_var,
                          value=theme, command=lambda t=theme: self.apply_theme(t),
                          bg="#1e1e1e", fg="white", selectcolor="#2d2d2d").pack(anchor="w", padx=20)

        # Прочие настройки
        options_frame = tk.LabelFrame(tab, text="Опции", bg="#1e1e1e", fg="white")
        options_frame.pack(fill="x", padx=10, pady=10)

        self.auto_venv_var = tk.BooleanVar(value=config.get("auto_venv", True))
        tk.Checkbutton(options_frame, text="Автоматически создавать виртуальное окружение",
                      variable=self.auto_venv_var, bg="#1e1e1e", fg="white",
                      selectcolor="#2d2d2d").pack(anchor="w", padx=5, pady=5)

        self.auto_deps_var = tk.BooleanVar(value=config.get("auto_install_deps", False))
        tk.Checkbutton(options_frame, text="Автоматически устанавливать зависимости",
                      variable=self.auto_deps_var, bg="#1e1e1e", fg="white",
                      selectcolor="#2d2d2d").pack(anchor="w", padx=5, pady=5)

        self.log_file_var = tk.BooleanVar(value=config.get("log_to_file", True))
        tk.Checkbutton(options_frame, text="Логирование в файл",
                      variable=self.log_file_var, bg="#1e1e1e", fg="white",
                      selectcolor="#2d2d2d").pack(anchor="w", padx=5, pady=5)

        tk.Button(options_frame, text="💾 Сохранить настройки", command=self.save_settings,
                 bg="#007acc", fg="white").pack(pady=10)

        self.settings_tab = tab

    def create_logs_tab(self):
        """Вкладка: Логи"""
        tab = tk.Frame(self.notebook, bg="#1e1e1e")
        self.notebook.add(tab, text="📋 Логи")

        self.log_box = scrolledtext.ScrolledText(tab, bg="#0f0f0f", fg="#8cff7a",
                                                 font=("Consolas", 10), state="disabled")
        self.log_box.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Button(tab, text="🧹 Очистить логи", command=self.clear_logs,
                 bg="#2d2d2d", fg="white").pack(pady=5)

        self.logs_tab = tab

        # Приветственное сообщение
        self.log("🚀 SmartBot Launcher v2.0 готов к работе!")

    # ------------------------------- #
    # Функции управления окном
    # ------------------------------- #
    def start_move(self, event):
        self.root.x = event.x
        self.root.y = event.y

    def do_move(self, event):
        if hasattr(self.root, 'x'):
            x = self.root.winfo_pointerx() - self.root.x
            y = self.root.winfo_pointery() - self.root.y
            self.root.geometry(f"+{x}+{y}")

    def toggle_maximize(self):
        if self.root.state() == "normal":
            self.root.state("zoomed")
        else:
            self.root.state("normal")

    def on_close(self):
        """Сохранение настроек при закрытии"""
        # Сохраняем размер окна
        config.config["window"]["width"] = self.root.winfo_width()
        config.config["window"]["height"] = self.root.winfo_height()
        config.save_config()

        # Убиваем процессы
        for proc in self.running_processes:
            try:
                proc.terminate()
            except:
                pass

        self.root.destroy()

    # ------------------------------- #
    # Функции работы с проектами
    # ------------------------------- #
    def choose_project(self):
        path = filedialog.askdirectory(title="Выберите папку проекта")
        if path:
            self.selected_path = path
            self.path_label.config(text=f"Проект: {path}")
            config.add_recent_project(path)
            self.update_recent_projects()
            self.init_project(path)
            self.update_project_info()
            self.log(f"✅ Проект выбран: {path}")

    def load_recent_project(self, event):
        """Загрузка проекта из списка недавних"""
        selection = self.recent_listbox.curselection()
        if selection:
            path = self.recent_listbox.get(selection[0])
            if os.path.exists(path):
                self.selected_path = path
                self.path_label.config(text=f"Проект: {path}")
                config.set("last_project", path)
                self.update_project_info()
                self.log(f"✅ Загружен проект: {path}")
            else:
                messagebox.showwarning("Ошибка", "Папка проекта не найдена")

    def update_recent_projects(self):
        """Обновление списка недавних проектов"""
        self.recent_listbox.delete(0, tk.END)
        for project in config.get_recent_projects():
            self.recent_listbox.insert(tk.END, project)

    def update_project_info(self):
        """Обновление информации о проекте"""
        if not self.selected_path:
            return

        self.project_info.config(state="normal")
        self.project_info.delete("1.0", "end")

        info = f"📂 Путь: {self.selected_path}\n\n"

        # Тип проекта
        try:
            ptype = detect_project_type(self.selected_path)
            info += f"🔍 Тип: {ptype}\n\n"
        except:
            info += "🔍 Тип: Не удалось определить\n\n"

        # Файлы
        try:
            files = os.listdir(self.selected_path)
            py_files = [f for f in files if f.endswith('.py')]
            info += f"📄 Python файлов: {len(py_files)}\n"

            if os.path.exists(os.path.join(self.selected_path, "requirements.txt")):
                info += "✅ requirements.txt найден\n"

            if os.path.exists(os.path.join(self.selected_path, ".git")):
                info += "✅ Git репозиторий\n"
        except:
            pass

        self.project_info.insert("1.0", info)
        self.project_info.config(state="disabled")

    def init_project(self, path):
        """Инициализация проекта"""
        folders = ["src", "config", "assets", "logs"]
        for f in folders:
            os.makedirs(os.path.join(path, f), exist_ok=True)

        # Создаём venv если включено
        if self.auto_venv_var.get():
            venv_path = os.path.join(path, "venv")
            if not os.path.exists(venv_path):
                self.log("🔧 Создание виртуального окружения...")
                threading.Thread(target=self.create_venv, args=(path,), daemon=True).start()

        self.log(f"🛠 Проект инициализирован: {path}")

    def create_venv(self, path):
        """Создание виртуального окружения"""
        try:
            subprocess.run(["python", "-m", "venv", os.path.join(path, "venv")], check=True)
            self.log("✅ Виртуальное окружение создано")
        except Exception as e:
            self.log(f"❌ Ошибка создания venv: {e}")

    def detect_project(self):
        """Определение типа проекта"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        try:
            ptype = detect_project_type(self.selected_path)
            messagebox.showinfo("Результат", f"🚀 Определён тип проекта: {ptype}")
            self.log(f"🚀 Тип проекта: {ptype}")
            self.update_project_info()
        except Exception as e:
            messagebox.showerror("Ошибка", f"❌ Не удалось определить тип проекта:\n{e}")
            self.log(f"❌ Ошибка: {e}")

    # ------------------------------- #
    # Код
    # ------------------------------- #
    def insert_code(self):
        """Умная вставка кода"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        code = self.code_text.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Пусто", "Вставьте код")
            return

        self.smart_insert(code, self.selected_path)

    def smart_insert(self, code, project_path):
        """Умное определение куда вставить код"""
        if code.startswith("{") or code.startswith("["):
            target = os.path.join(project_path, "config", "config.json")
            with open(target, "w", encoding="utf-8") as f:
                f.write(code)
            self.log(f"💾 Сохранено в config.json")
            return

        if "python-telegram-bot" in code or "requests" in code or "==" in code:
            target = os.path.join(project_path, "requirements.txt")
            with open(target, "a", encoding="utf-8") as f:
                f.write(code + "\n")
            self.log(f"📦 Добавлено в requirements.txt")
            return

        # Вставка в bot.py
        bot_path = os.path.join(project_path, "src", "bot.py")
        if not os.path.exists(bot_path):
            with open(bot_path, "w", encoding="utf-8") as f:
                f.write("# SmartBot Template\n")

        with open(bot_path, "a", encoding="utf-8") as f:
            f.write("\n" + code + "\n")

        self.log(f"🤖 Добавлено в bot.py")

    def paste_from_clipboard(self):
        """Вставка из буфера обмена"""
        try:
            self.code_text.insert("insert", self.root.clipboard_get())
        except:
            pass

    # ------------------------------- #
    # Инструменты
    # ------------------------------- #
    def install_requirements(self):
        """Установка зависимостей"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        req_path = os.path.join(self.selected_path, "requirements.txt")
        if not os.path.exists(req_path):
            self.log("❌ requirements.txt не найден")
            return

        self.log("📦 Установка зависимостей...")
        threading.Thread(target=self._install_deps, args=(req_path,), daemon=True).start()

    def _install_deps(self, req_path):
        """Установка зависимостей в отдельном потоке"""
        try:
            result = subprocess.run(["pip", "install", "-r", req_path],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                self.log("✅ Зависимости установлены")
            else:
                self.log(f"❌ Ошибка установки:\n{result.stderr}")
        except Exception as e:
            self.log(f"❌ Ошибка: {e}")

    def run_bot(self):
        """Запуск бота"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        bot_path = os.path.join(self.selected_path, "src", "bot.py")
        if not os.path.exists(bot_path):
            self.log(f"❌ Файл не найден: {bot_path}")
            return

        self.log("🚀 Запуск бота...")
        threading.Thread(target=self._run_bot, args=(bot_path,), daemon=True).start()

    def _run_bot(self, bot_path):
        """Запуск бота в отдельном потоке"""
        try:
            process = subprocess.Popen(
                ["python", bot_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=self.selected_path
            )
            self.running_processes.append(process)
            self.update_process_list()

            for line in process.stdout:
                self.log(line.strip())

            self.running_processes.remove(process)
            self.update_process_list()
        except Exception as e:
            self.log(f"❌ Ошибка запуска: {e}")

    def update_process_list(self):
        """Обновление списка процессов"""
        self.process_listbox.delete(0, tk.END)
        for i, proc in enumerate(self.running_processes):
            self.process_listbox.insert(tk.END, f"Процесс {i+1} (PID: {proc.pid})")

    def kill_process(self):
        """Остановка выбранного процесса"""
        selection = self.process_listbox.curselection()
        if selection and self.running_processes:
            idx = selection[0]
            if idx < len(self.running_processes):
                proc = self.running_processes[idx]
                proc.terminate()
                self.log(f"🛑 Процесс {proc.pid} остановлен")
                self.update_process_list()

    # Git функции
    def git_status(self):
        """Git status"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        try:
            result = subprocess.run(["git", "status"], cwd=self.selected_path,
                                  capture_output=True, text=True)
            self.log(f"📊 Git Status:\n{result.stdout}")
        except Exception as e:
            self.log(f"❌ Ошибка Git: {e}")

    def git_commit(self):
        """Git commit"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        message = simpledialog.askstring("Git Commit", "Введите сообщение коммита:")
        if message:
            try:
                subprocess.run(["git", "add", "."], cwd=self.selected_path, check=True)
                subprocess.run(["git", "commit", "-m", message], cwd=self.selected_path, check=True)
                self.log(f"✅ Коммит создан: {message}")
            except Exception as e:
                self.log(f"❌ Ошибка Git: {e}")

    def git_push(self):
        """Git push"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        try:
            result = subprocess.run(["git", "push"], cwd=self.selected_path,
                                  capture_output=True, text=True)
            self.log(f"🔼 Git Push:\n{result.stdout}")
        except Exception as e:
            self.log(f"❌ Ошибка Git: {e}")

    # Telegram
    def save_token(self):
        """Сохранение токена"""
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showwarning("Токен пуст", "Введите токен бота")
            return

        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        config_path = os.path.join(self.selected_path, "config", "config.json")
        cfg = {}
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
            except:
                pass

        cfg["token"] = token
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)

        self.log("🔐 Токен сохранён")

    def check_token(self):
        """Проверка токена"""
        if not self.selected_path:
            messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта")
            return

        config_path = os.path.join(self.selected_path, "config", "config.json")
        if not os.path.exists(config_path):
            self.log("❌ config.json не найден")
            return

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)

            token = cfg.get("token")
            if not token:
                self.log("❌ Токен не найден в config.json")
                return

            url = f"https://api.telegram.org/bot{token}/getMe"
            response = requests.get(url, timeout=5)
            data = response.json()

            if data.get("ok"):
                bot = data["result"]
                self.log(f"✅ Бот: {bot['first_name']} (@{bot['username']})")
                messagebox.showinfo("Успех", f"✅ Бот подключён: {bot['first_name']}")
            else:
                self.log("❌ Неверный токен")
                messagebox.showerror("Ошибка", "❌ Неверный токен")
        except Exception as e:
            self.log(f"❌ Ошибка проверки: {e}")

    # ------------------------------- #
    # Настройки
    # ------------------------------- #
    def save_settings(self):
        """Сохранение настроек"""
        config.set("auto_venv", self.auto_venv_var.get())
        config.set("auto_install_deps", self.auto_deps_var.get())
        config.set("log_to_file", self.log_file_var.get())
        self.log("💾 Настройки сохранены")
        messagebox.showinfo("Успех", "Настройки сохранены")

    def apply_theme(self, theme_name):
        """Применение темы"""
        if theme_name not in THEMES:
            return

        self.current_theme = theme_name
        config.set("theme", theme_name)
        theme = THEMES[theme_name]

        # Применяем тему ко всем виджетам
        self.root.configure(bg=theme["bg_secondary"])

        # Обновляем стили ttk
        style = ttk.Style()
        style.configure("TNotebook", background=theme["bg_secondary"])
        style.configure("TNotebook.Tab", background=theme["button_bg"],
                       foreground=theme["button_fg"], padding=[10, 5])
        style.map("TNotebook.Tab", background=[("selected", theme["accent"])])

        self.log(f"🎨 Тема изменена на: {theme_name}")

    # ------------------------------- #
    # Логирование
    # ------------------------------- #
    def log(self, msg):
        """Вывод в лог"""
        self.log_box.config(state="normal")
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)
        self.log_box.config(state="disabled")

        # Логирование в файл
        if config.get("log_to_file", True):
            try:
                log_dir = "logs"
                os.makedirs(log_dir, exist_ok=True)
                with open(os.path.join(log_dir, "launcher.log"), "a", encoding="utf-8") as f:
                    f.write(f"{msg}\n")
            except:
                pass

    def clear_logs(self):
        """Очистка логов"""
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

# ------------------------------- #
# Запуск
# ------------------------------- #
if __name__ == "__main__":
    root = tk.Tk()
    app = SmartBotLauncher(root)
    root.mainloop()
