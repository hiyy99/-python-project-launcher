import tkinter as tk
from tkinter import filedialog, messagebox
import os
import json
import subprocess
import threading
import requests
from ui.styles import THEMES
from launcher_modules.detector import detect_project_type

# ------------------------------- #
# Инициализация окна
# ------------------------------- #
root = tk.Tk()
root.title("SmartBot Launcher")
root.geometry("1000x700")
root.minsize(800, 600)
root.resizable(True, True)
root.configure(bg="#1e1e1e")

# Используем стандартное окно (остаётся в панели задач и Alt+Tab)
# но применяем кастомный заголовок как часть GUI

# ------------------------------- #
# Кастомный заголовок
# ------------------------------- #
title_bar = tk.Frame(root, bg="#0f0f0f", relief="flat", bd=0, height=35)
title_bar.pack(fill="x", side="top")
title_bar.pack_propagate(False)

title_label_bar = tk.Label(
    title_bar,
    text="🚀 SmartBot Launcher",
    bg="#0f0f0f",
    fg="#00ffcc",
    font=("Segoe UI", 12, "bold")
)
title_label_bar.pack(side="left", padx=10, pady=5)

# --- Функции управления окном ---
def minimize_window():
    root.iconify()

def toggle_maximize():
    if root.state() == "normal":
        root.state("zoomed")
    else:
        root.state("normal")

def start_move(event):
    root.x = event.x
    root.y = event.y

def stop_move(event):
    root.x = None
    root.y = None

def do_move(event):
    if hasattr(root, 'x') and root.x is not None:
        x = root.winfo_pointerx() - root.x
        y = root.winfo_pointery() - root.y
        root.geometry(f"+{x}+{y}")

def do_resize(event):
    new_width = event.x_root - root.winfo_rootx()
    new_height = event.y_root - root.winfo_rooty()
    if new_width >= 800 and new_height >= 600:
        root.geometry(f"{new_width}x{new_height}")

# --- Кнопки управления окном ---
close_btn = tk.Button(title_bar, text="✖", bg="#0f0f0f", fg="red", bd=0, command=root.destroy, font=("Segoe UI", 12))
close_btn.pack(side="right", padx=5)

max_btn = tk.Button(title_bar, text="⬜", bg="#0f0f0f", fg="white", bd=0, command=toggle_maximize, font=("Segoe UI", 10))
max_btn.pack(side="right", padx=5)

min_btn = tk.Button(title_bar, text="🗕", bg="#0f0f0f", fg="white", bd=0, command=minimize_window, font=("Segoe UI", 12))
min_btn.pack(side="right", padx=5)

# --- Биндинги для перемещения окна ---
title_bar.bind("<ButtonPress-1>", start_move)
title_bar.bind("<ButtonRelease-1>", stop_move)
title_bar.bind("<B1-Motion>", do_move)

title_label_bar.bind("<ButtonPress-1>", start_move)
title_label_bar.bind("<ButtonRelease-1>", stop_move)
title_label_bar.bind("<B1-Motion>", do_move)

# --- Resize зона (правый нижний угол) ---
resize_grip = tk.Label(root, text="◢", bg="#1e1e1e", fg="#666", cursor="size_nw_se", font=("Arial", 10))
resize_grip.place(relx=1.0, rely=1.0, anchor="se")
resize_grip.bind("<B1-Motion>", do_resize)

# ------------------------------- #
selected_path = ""
current_theme = "dark"

# ------------------------------- #
# Логирование
# ------------------------------- #
def log(msg):
    log_box.config(state="normal")
    log_box.insert(tk.END, msg + "\n")
    log_box.see(tk.END)
    log_box.config(state="disabled")

# ------------------------------- #
# Автоинициализация проекта
# ------------------------------- #
def init_project(path):
    folders = ["src", "config", "assets", "logs"]
    for f in folders:
        os.makedirs(os.path.join(path, f), exist_ok=True)
    for fname in ["notes.json", "users.json"]:
        fpath = os.path.join(path, "config", fname)
        if not os.path.exists(fpath):
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump({}, f, ensure_ascii=False, indent=2)
    req_path = os.path.join(path, "requirements.txt")
    if not os.path.exists(req_path):
        with open(req_path, "w", encoding="utf-8") as f:
            f.write("python-telegram-bot==20.3\n")
    bot_path = os.path.join(path, "src", "bot.py")
    if not os.path.exists(bot_path):
        with open(bot_path, "w", encoding="utf-8") as f:
            f.write("""# --- IMPORTS ---
# --- GLOBALS ---
# --- FUNCTIONS ---
# --- HANDLERS ---
# --- MAIN ---
if __name__ == "__main__":
    print("✅ Шаблон бота готов. Вставь сюда код.")
""")
    log(f"🛠 Проект инициализирован в {path}")

# ------------------------------- #
# Умная вставка кода
# ------------------------------- #
def smart_insert(code: str, project_path: str):
    code = code.strip()
    if code.startswith("{") or code.startswith("["):
        target = os.path.join(project_path, "config", "config.json")
        with open(target, "w", encoding="utf-8") as f:
            f.write(code)
        log(f"💾 Код распознан как CONFIG → {target}")
        return
    if "python-telegram-bot" in code or "requests" in code:
        target = os.path.join(project_path, "requirements.txt")
        with open(target, "a", encoding="utf-8") as f:
            f.write(code + "\n")
        log(f"📦 Код распознан как requirements → {target}")
        return
    bot_path = os.path.join(project_path, "src", "bot.py")
    with open(bot_path, "r", encoding="utf-8") as f:
        bot_code = f.read()
    if "import" in code:
        bot_code = bot_code.replace("# --- IMPORTS ---", code + "\n# --- IMPORTS ---")
    elif code.startswith("def "):
        bot_code = bot_code.replace("# --- FUNCTIONS ---", code + "\n# --- FUNCTIONS ---")
    elif "CommandHandler" in code or "async def" in code:
        bot_code = bot_code.replace("# --- HANDLERS ---", code + "\n# --- HANDLERS ---")
    else:
        bot_code = bot_code.replace("# --- GLOBALS ---", code + "\n# --- GLOBALS ---")
    with open(bot_path, "w", encoding="utf-8") as f:
        f.write(bot_code)
    log(f"🤖 Код распознан как BOT → {bot_path}")

# ------------------------------- #
# Управление проектом
# ------------------------------- #
def choose_project():
    global selected_path
    path = filedialog.askdirectory(title="Выберите папку проекта")
    if path:
        selected_path = path
        path_label.config(text=f"Проект: {path}")
        init_project(selected_path)
        log("✅ Папка проекта выбрана и подготовлена.")

def insert_code():
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return
    code = code_text.get("1.0", tk.END)
    if not code.strip():
        messagebox.showwarning("Пусто", "Вставьте код.")
        return
    smart_insert(code, selected_path)

def clear_code_field():
    code_text.delete("1.0", "end")

def paste_from_clipboard():
    try:
        code_text.insert("insert", root.clipboard_get())
    except:
        pass

def open_project():
    folder = filedialog.askdirectory()
    if folder:
        log(f"📂 Открыт проект: {folder}")

def run_bot():
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return
    bot_path = os.path.join(selected_path, "src", "bot.py")
    if not os.path.exists(bot_path):
        log(f"❌ Не найден {bot_path}")
        return
    def task():
        try:
            process = subprocess.Popen(
                ["python", bot_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            for line in process.stdout:
                log(line.strip())
        except Exception as e:
            log(f"❌ Ошибка запуска: {e}")
    threading.Thread(target=task, daemon=True).start()
    log("🚀 Бот запущен...")

def install_requirements():
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return
    req_path = os.path.join(selected_path, "requirements.txt")
    if not os.path.exists(req_path):
        log("❌ requirements.txt не найден.")
        return
    def task():
        try:
            subprocess.run(["pip", "install", "-r", req_path], check=True)
            log("✅ Зависимости установлены.")
        except Exception as e:
            log(f"❌ Ошибка установки: {e}")
    threading.Thread(target=task, daemon=True).start()

def save_token():
    token = token_entry.get().strip()
    if not token:
        messagebox.showwarning("Токен пуст", "Введите токен бота.")
        return
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return
    config_path = os.path.join(selected_path, "config", "config.json")
    config = {}
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
        except:
            pass
    config["token"] = token
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    log("🔐 Токен сохранён в config.json")

def check_token():
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return
    config_path = os.path.join(selected_path, "config", "config.json")
    if not os.path.exists(config_path):
        log("❌ config.json не найден.")
        return
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        token = config.get("token")
        if not token:
            log("❌ Токен не найден в config.json")
            return
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url)
        data = response.json()
        if data.get("ok"):
            bot = data["result"]
            log(f"✅ Бот: {bot['first_name']} (@{bot['username']})")
        else:
            log("❌ Неверный токен или ошибка API.")
    except Exception as e:
        log(f"❌ Ошибка проверки токена: {e}")

def generate_readme():
    if not selected_path:
        messagebox.showwarning("Нет проекта", "Сначала выберите папку проекта.")
        return

    readme_path = os.path.join(selected_path, "README.md")
    content = (
        "# SmartBot Launcher\n\n"
        "Умный лаунчер для Telegram-ботов. Позволяет:\n"
        "- Инициализировать структуру проекта\n"
        "- Умно вставлять код в нужные файлы\n"
        "- Сохранять и проверять токен Telegram\n"
        "- Устанавливать зависимости\n"
        "- Запускать бота прямо из GUI\n\n"
        "## Установка\n"
        "pip install -r requirements.txt\n\n"
        "## Запуск\n"
        "python launcher.py\n\n"
        "## Telegram\n"
        "- Вставьте токен в поле\n"
        "- Нажмите «Проверить токен»\n"
        "- Убедитесь, что бот активен\n\n"
        "## Автор\n"
        "Создан Николайо — автоматизатор, продуктолог и мастер вирусных решений.\n"
    )

    try:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(content)
        log(f"📘 README.md создан → {readme_path}")
    except Exception as e:
        log(f"❌ Ошибка создания README: {e}")

# ------------------------------- #
# UI
# ------------------------------- #
title_label = tk.Label(
    root,
    text="🚀 SmartBot Launcher by Николайо",
    bg="#1e1e1e",
    fg="#00ffcc",
    font=("Segoe UI", 16, "bold"),
    pady=10
)
title_label.pack(fill="x")

# ------------------------------- #
# Заголовок и путь
# ------------------------------- #
tk.Button(root, text="Выбрать проект", command=choose_project, bg="#444", fg="white", font=("Segoe UI", 12)).pack(pady=10, fill="x", padx=20)
path_label = tk.Label(root, text="Проект: [не выбран]", bg="#1e1e1e", fg="#00ffcc")
path_label.pack(pady=5)

# ------------------------------- #
# Telegram: токен
# ------------------------------- #
tk.Label(root, text="Токен Telegram:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=20)
token_frame = tk.Frame(root, bg="#1e1e1e")
token_frame.pack(fill="x", padx=20, pady=5)

token_entry = tk.Entry(token_frame, bg="#121212", fg="#e6e6e6", insertbackground="white", font=("Consolas", 11))
token_entry.pack(side="left", fill="x", expand=True)

tk.Button(token_frame, text="💾 Сохранить", command=save_token, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(token_frame, text="🔍 Проверить токен", command=check_token, bg="#2d2d2d", fg="white").pack(side="left", padx=5)

# ------------------------------- #
# Вставка кода
# ------------------------------- #
tk.Label(root, text="Вставьте код:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=20)
code_text = tk.Text(root, bg="#121212", fg="#e6e6e6", insertbackground="white", font=("Consolas", 11), height=18)
code_text.pack(fill="both", expand=True, padx=20, pady=6)

# ------------------------------- #
# Контекстные меню (code_text и token_entry)
# ------------------------------- #
ctx_menu = tk.Menu(root, tearoff=0)
def copy_selection():
    try:
        sel = code_text.get("sel.first", "sel.last")
        root.clipboard_clear()
        root.clipboard_append(sel)
    except tk.TclError:
        pass
def paste_clipboard():
    try:
        code_text.insert("insert", root.clipboard_get())
    except tk.TclError:
        pass
ctx_menu.add_command(label="Копировать", command=copy_selection)
ctx_menu.add_command(label="Вставить", command=paste_clipboard)
def show_ctx_menu(e):
    code_text.focus_set()
    ctx_menu.tk_popup(e.x_root, e.y_root)
    ctx_menu.grab_release()
code_text.bind("<Button-3>", show_ctx_menu)

token_menu = tk.Menu(root, tearoff=0)
def token_copy():
    try:
        sel = token_entry.selection_get()
        root.clipboard_clear()
        root.clipboard_append(sel)
    except tk.TclError:
        pass
def token_paste():
    try:
        token_entry.insert("insert", root.clipboard_get())
    except tk.TclError:
        pass
def token_select_all(event=None):
    token_entry.select_range(0, tk.END)
    token_entry.icursor(tk.END)
    return "break"
token_menu.add_command(label="Копировать", command=token_copy)
token_menu.add_command(label="Вставить", command=token_paste)
def show_token_menu(e):
    token_entry.focus_set()
    token_menu.tk_popup(e.x_root, e.y_root)
    token_menu.grab_release()
token_entry.bind("<Button-3>", show_token_menu)
token_entry.bind("<Control-a>", token_select_all)

# ------------------------------- #
# Переключение темы (через styles.py)
# ------------------------------- #
def switch_theme():
    global current_theme
    theme = THEMES[current_theme]

    root.configure(bg=theme["bg"])
    path_label.configure(bg=theme["bg"], fg=theme["accent"], font=theme["font_main"])
    token_frame.configure(bg=theme["bg"])
    token_entry.configure(bg=theme["bg"], fg=theme["fg"], insertbackground=theme["fg"], font=theme["font_code"])
    code_text.configure(bg=theme["bg"], fg=theme["fg"], insertbackground=theme["fg"], font=theme["font_code"])
    log_box.configure(bg=theme["bg"], fg=theme["fg"], font=theme["font_log"])
    btn_frame.configure(bg=theme["bg"])
    title_label.configure(bg=theme["bg"], fg=theme["accent"], font=theme["font_title"])
    title_bar.configure(bg=theme["bg"])
    title_label_bar.configure(bg=theme["bg"], fg=theme["accent"])

    current_theme = "light" if current_theme == "dark" else "dark"

def on_detect():
    folder = filedialog.askdirectory(title="Выберите папку проекта")
    if not folder:
        return
    try:
        ptype = detect_project_type(folder)
        messagebox.showinfo("Результат", f"🚀 Определён тип проекта: {ptype}")
        log(f"🚀 Определён тип проекта: {ptype}")
    except Exception as e:
        messagebox.showerror("Ошибка", f"❌ Не удалось определить тип проекта:\n{e}")
        log(f"❌ Ошибка определения проекта: {e}")

# ------------------------------- #
# Кнопки управления
# ------------------------------- #
btn_frame = tk.Frame(root, bg="#1e1e1e")
btn_frame.pack(fill="x", padx=20, pady=10)

tk.Button(btn_frame, text="🎨 Сменить тему", command=switch_theme, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="🔍 Определить проект", command=on_detect, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="💾 Умная вставка", command=insert_code, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="🧹 Очистить", command=clear_code_field, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="📋 Вставить из буфера", command=paste_from_clipboard, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="📦 Установить зависимости", command=install_requirements, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="📘 Сгенерировать README", command=generate_readme, bg="#2d2d2d", fg="white").pack(side="left", padx=5)
tk.Button(btn_frame, text="🚀 Запустить бота", command=run_bot, bg="#007acc", fg="white").pack(side="right", padx=5)

# ------------------------------- #
# Лог-бокс
# ------------------------------- #
tk.Label(root, text="Логи:", bg="#1e1e1e", fg="#888").pack(anchor="w", padx=20)
log_box = tk.Text(root, bg="#0f0f0f", fg="#8cff7a", font=("Consolas", 10), height=8, state="disabled")
log_box.pack(fill="both", expand=True, padx=20, pady=6)

# ------------------------------- #
# Запуск
# ------------------------------- #
log("🚀 Готово. Выберите папку проекта, вставьте код, сохраните токен и нажмите «Умная вставка».")
root.mainloop()
