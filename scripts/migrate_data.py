#!/usr/bin/env python3
"""
Скрипт для миграции данных из основных БД в реплики
"""
import sys
import os

try:
    import pymongo
except ImportError:
    print("Ошибка: модуль pymongo не установлен")
    print("\nДля установки используйте виртуальное окружение (рекомендуется):")
    print("  ./setup_env.sh")
    print("  source venv/bin/activate")
    print("\nИли установите с флагом (не рекомендуется):")
    print("  pip3 install --break-system-packages pymongo==4.6.1")
    sys.exit(1)

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'blockchain-sync'))

from sync_service import BlockchainReplicator

def migrate():
    """Миграция данных в реплики"""
    print("Начало миграции данных в реплики...\n")
    print("Примечание: При локальном запуске могут возникать проблемы с подключением pymongo к MongoDB.")
    print("Сервис blockchain-sync внутри Docker контейнера работает нормально.\n")
    
    try:
        replicator = BlockchainReplicator()
        replicator.migrate_data_to_replicas()
        
        print("\nМиграция завершена")
        print("Проверка синхронизации...")
        replicator.verify_replica_sync()
    except Exception as e:
        print(f"\nОшибка миграции: {e}")
        print("\nРекомендация: Используйте сервис blockchain-sync, который автоматически мигрирует данные.")
        print("Он запускается автоматически при старте docker-compose up")
        sys.exit(1)

if __name__ == '__main__':
    migrate()

