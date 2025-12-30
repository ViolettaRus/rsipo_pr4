#!/bin/bash
# Скрипт для настройки виртуального окружения

set -e

echo "Настройка виртуального окружения Python..."

# Создание виртуального окружения
if [ ! -d "venv" ]; then
    echo "Создание виртуального окружения..."
    python3 -m venv venv
fi

# Активация виртуального окружения
echo "Активация виртуального окружения..."
source venv/bin/activate

# Установка зависимостей
echo "Установка зависимостей..."
pip install -r requirements.txt

echo ""
echo "✓ Виртуальное окружение настроено!"
echo ""
echo "Для активации виртуального окружения в будущем выполните:"
echo "  source venv/bin/activate"
echo ""
echo "Для деактивации:"
echo "  deactivate"

