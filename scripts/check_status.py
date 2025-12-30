#!/usr/bin/env python3
"""
Скрипт для проверки статуса всех компонентов системы
"""
import sys

try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure
except ImportError:
    print("Ошибка: модуль pymongo не установлен")
    print("\nДля установки используйте виртуальное окружение (рекомендуется):")
    print("  ./setup_env.sh")
    print("  source venv/bin/activate")
    print("\nИли установите с флагом (не рекомендуется):")
    print("  pip3 install --break-system-packages pymongo==4.6.1")
    sys.exit(1)

def check_connection(name, uri, timeout=3000):
    """Проверка подключения к БД"""
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=timeout)
        client.admin.command('ping')
        return True, "✓"
    except ConnectionFailure:
        return False, "✗"
    except Exception as e:
        return False, f"✗ ({str(e)[:30]})"

def main():
    print("=" * 60)
    print("СТАТУС СИСТЕМЫ")
    print("=" * 60)
    
    # Основные БД
    print("\n[Основные базы данных]")
    databases = [
        ("DB1", "mongodb://admin1:adminpass1@localhost:27017/db1?authSource=admin"),
        ("DB2", "mongodb://admin2:adminpass2@localhost:27018/db2?authSource=admin"),
        ("DB3", "mongodb://admin3:adminpass3@localhost:27019/db3?authSource=admin"),
    ]
    
    for name, uri in databases:
        status, icon = check_connection(name, uri)
        print(f"  {icon} {name}")
    
    # Реплики
    print("\n[Реплики]")
    replicas = [
        ("Replica1", "mongodb://replica_admin1:replicapass1@localhost:27020/blockchain?authSource=admin"),
        ("Replica2", "mongodb://replica_admin2:replicapass2@localhost:27021/blockchain?authSource=admin"),
        ("Replica3", "mongodb://replica_admin3:replicapass3@localhost:27022/blockchain?authSource=admin"),
    ]
    
    for name, uri in replicas:
        status, icon = check_connection(name, uri)
        print(f"  {icon} {name}")
    
    # Проверка документов
    print("\n[Документы в основных БД]")
    for db_num, port in [(1, 27017), (2, 27018), (3, 27019)]:
        uri = f"mongodb://admin{db_num}:adminpass{db_num}@localhost:{port}/db{db_num}?authSource=admin"
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            db = client[f'db{db_num}']
            count = db.documents.count_documents({})
            print(f"  DB{db_num}: {count} документов")
        except:
            print(f"  DB{db_num}: недоступна")
    
    # Проверка блоков в репликах
    print("\n[Блоки в репликах]")
    for rep_num, port in [(1, 27020), (2, 27021), (3, 27022)]:
        uri = f"mongodb://replica_admin{rep_num}:replicapass{rep_num}@localhost:{port}/blockchain?authSource=admin"
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            db = client['blockchain']
            count = db.blocks.count_documents({})
            print(f"  Replica{rep_num}: {count} блоков")
        except:
            print(f"  Replica{rep_num}: недоступна")
    
    print("\n" + "=" * 60)

if __name__ == '__main__':
    main()

