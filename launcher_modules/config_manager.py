import json
import os
from pathlib import Path

class ConfigManager:
    """Управление конфигурацией лаунчера"""

    def __init__(self, config_file="launcher_config.json"):
        self.config_file = Path(config_file)
        self.config = self.load_config()

    def load_config(self):
        """Загрузка конфигурации из файла"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Ошибка загрузки конфига: {e}")
                return self.default_config()
        return self.default_config()

    def default_config(self):
        """Конфигурация по умолчанию"""
        return {
            "theme": "dark",
            "last_project": "",
            "recent_projects": [],
            "window": {
                "width": 1000,
                "height": 700,
                "x": None,
                "y": None
            },
            "auto_venv": True,
            "auto_install_deps": False,
            "log_to_file": True,
            "max_recent_projects": 10
        }

    def save_config(self):
        """Сохранение конфигурации в файл"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения конфига: {e}")

    def get(self, key, default=None):
        """Получить значение из конфига"""
        return self.config.get(key, default)

    def set(self, key, value):
        """Установить значение в конфиге"""
        self.config[key] = value
        self.save_config()

    def add_recent_project(self, path):
        """Добавить проект в список недавних"""
        recent = self.config.get("recent_projects", [])

        # Убираем дубликаты
        if path in recent:
            recent.remove(path)

        # Добавляем в начало
        recent.insert(0, path)

        # Ограничиваем количество
        max_recent = self.config.get("max_recent_projects", 10)
        recent = recent[:max_recent]

        self.config["recent_projects"] = recent
        self.config["last_project"] = path
        self.save_config()

    def get_recent_projects(self):
        """Получить список недавних проектов"""
        recent = self.config.get("recent_projects", [])
        # Фильтруем несуществующие пути
        return [p for p in recent if os.path.exists(p)]
