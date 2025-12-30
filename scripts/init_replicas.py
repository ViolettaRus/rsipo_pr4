#!/usr/bin/env python3
"""
Скрипт для инициализации реплик
"""
import time
import sys

try:
    from pymongo import MongoClient
except ImportError:
    print("Ошибка: модуль pymongo не установлен")
    print("\nДля установки используйте виртуальное окружение (рекомендуется):")
    print("  ./setup_env.sh")
    print("  source venv/bin/activate")
    print("\nИли установите с флагом (не рекомендуется):")
    print("  pip3 install --break-system-packages pymongo==4.6.1")
    sys.exit(1)

def init_replicas():
    """Инициализация всех реплик"""
    replicas = [
        ('replica1', 27020, 'replica_admin1', 'replicapass1'),
        ('replica2', 27021, 'replica_admin2', 'replicapass2'),
        ('replica3', 27022, 'replica_admin3', 'replicapass3')
    ]
    
    print("Инициализация реплик...\n")
    
    for name, port, user, password in replicas:
        uri = f"mongodb://{user}:{password}@localhost:{port}/blockchain?authSource=admin"
        
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            db = client['blockchain']
            
            # Проверка подключения
            client.admin.command('ping')
            
            # Создание коллекций
            if 'blocks' not in db.list_collection_names():
                db.create_collection('blocks')
            if 'chain' not in db.list_collection_names():
                db.create_collection('chain')
            
            print(f"✓ {name} инициализирована (порт {port})")
            
        except Exception as e:
            print(f"✗ Ошибка инициализации {name}: {e}")
    
    print("\nИнициализация реплик завершена")

if __name__ == '__main__':
    # Небольшая задержка для готовности контейнеров
    print("Ожидание готовности контейнеров...")
    time.sleep(5)
    init_replicas()

