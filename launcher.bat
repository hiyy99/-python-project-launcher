@echo off
chcp 65001 >nul
title AUTO PROJECT LAUNCHER

set /p pname="Введите имя проекта (папка): "

if not exist "%pname%" (
    echo ❌ Папка "%pname%" не найдена
    pause
    exit
)

cd "%pname%"

:: Определяем тип проекта по коду
set "ptype=Unknown"

:: Telegram Bot
findstr /C:"import telebot" *.py >nul 2>&1 && set "ptype=Telegram Bot"

:: Flask App
findstr /C:"from flask" *.py >nul 2>&1 && set "ptype=Flask App"

:: CLI Tool
findstr /C:"argparse" *.py >nul 2>&1 && set "ptype=CLI Tool"

:: ML Project
findstr /C:"torch" *.py >nul 2>&1 && set "ptype=ML Project"
findstr /C:"tensorflow" *.py >nul 2>&1 && set "ptype=ML Project"

echo 🚀 Определён тип проекта: %ptype%

:: Если есть requirements.txt — ставим зависимости
if exist requirements.txt (
    echo 📦 Устанавливаем зависимости...
    python -m pip install -r requirements.txt
)

:: Автозапуск
if exist main.py (
    echo ▶ Запуск main.py...
    python main.py
) else if exist app.py (
    echo ▶ Запуск app.py...
    python app.py
) else if exist train.py (
    echo ▶ Запуск train.py...
    python train.py
) else (
    echo ❌ Не найден исполняемый файл (main.py/app.py/train.py)
)

cd ..
pause
