#!/usr/bin/env python3
"""
Скрипт для проверки и установки зависимостей
"""
import sys
import subprocess

def check_pymongo():
    """Проверка наличия pymongo"""
    try:
        import pymongo
        print("✓ pymongo установлен")
        return True
    except ImportError:
        print("✗ pymongo не установлен")
        return False

def install_pymongo():
    """Установка pymongo"""
    print("\nУстановка pymongo...")
    
    # Сначала пробуем с --break-system-packages (для macOS)
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--break-system-packages", "pymongo==4.6.1"], 
                            stderr=subprocess.DEVNULL)
        print("✓ pymongo успешно установлен")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # Если не получилось, предлагаем виртуальное окружение
    print("✗ Не удалось установить pymongo в системное окружение")
    print("\nНа macOS рекомендуется использовать виртуальное окружение:")
    print("  ./setup_env.sh")
    print("  source venv/bin/activate")
    print("\nИли установите вручную с флагом:")
    print("  pip3 install --break-system-packages pymongo==4.6.1")
    return False

def main():
    print("Проверка зависимостей...")
    print("=" * 50)
    
    if check_pymongo():
        print("\n✓ Все зависимости установлены")
        return 0
    
    print("\nНеобходимо установить pymongo")
    response = input("Установить автоматически? (y/N): ").strip().lower()
    
    if response == 'y':
        if install_pymongo():
            return 0
        else:
            return 1
    else:
        print("\nДля установки используйте виртуальное окружение (рекомендуется):")
        print("  ./setup_env.sh")
        print("  source venv/bin/activate")
        print("\nИли установите с флагом (не рекомендуется):")
        print("  pip3 install --break-system-packages pymongo==4.6.1")
        return 1

if __name__ == '__main__':
    sys.exit(main())

