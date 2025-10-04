import os

def detect_project_type(path: str) -> str:
    """Определяет тип проекта на основе содержимого Python файлов"""
    try:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Путь не найден: {path}")

        if not os.path.isdir(path):
            raise NotADirectoryError(f"Путь не является директорией: {path}")

        files = os.listdir(path)
        code = ""

        for f in files:
            if f.endswith(".py"):
                try:
                    with open(os.path.join(path, f), encoding="utf-8", errors="ignore") as fh:
                        code += fh.read().lower()
                except Exception as e:
                    continue  # Пропускаем файлы, которые не удалось прочитать

        if not code:
            return "Unknown (нет Python файлов)"

        # Проверяем типы проектов
        if "import telebot" in code or "python-telegram-bot" in code:
            return "Telegram Bot"
        elif "from flask" in code or "import flask" in code:
            return "Flask App"
        elif "fastapi" in code or "from fastapi" in code:
            return "FastAPI App"
        elif "django" in code or "from django" in code:
            return "Django App"
        elif "argparse" in code or "sys.argv" in code:
            return "CLI Tool"
        elif "torch" in code or "tensorflow" in code or "sklearn" in code:
            return "ML Project"
        else:
            return "Unknown"

    except Exception as e:
        raise Exception(f"Ошибка при определении типа проекта: {str(e)}")

if __name__ == "__main__":
    folder = input("👉 Введите путь к проекту: ")
    print("🚀 Тип проекта:", detect_project_type(folder))
