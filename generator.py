# -*- coding: utf-8 -*-
import os
import shutil
import sys
import subprocess

PROJECT_TYPES = {
    "1": ("Telegram Bot", "templates/telegram_bot"),
    "2": ("Flask App", "templates/flask_app"),
    "3": ("CLI Tool", "templates/cli_tool"),
    "4": ("ML Project", "templates/ml_project"),
}

def install_requirements(path):
    req_file = os.path.join(path, "requirements.txt")
    if os.path.exists(req_file):
        print("Installing requirements...")
        subprocess.call([sys.executable, "-m", "pip", "install", "-r", req_file])

def main():
    print("=== Universal Project Generator ===")
    for key, (name, _) in PROJECT_TYPES.items():
        print(f"{key}. {name}")

    choice = input("Select project type: ").strip()
    if choice not in PROJECT_TYPES:
        print("Invalid choice")
        sys.exit(1)

    project_name = input("Enter project name: ").strip()
    if not project_name:
        print("Project name cannot be empty")
        sys.exit(1)

    target_path = os.path.join(os.getcwd(), project_name)
    if os.path.exists(target_path):
        print("Folder already exists")
        sys.exit(1)

    _, template_path = PROJECT_TYPES[choice]
    shutil.copytree(template_path, target_path)

    print(f"Project '{project_name}' created ({PROJECT_TYPES[choice][0]})")
    print(f"Path: {target_path}")

    install_requirements(target_path)

if __name__ == "__main__":
    main()
