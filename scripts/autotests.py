#!/usr/bin/env python3
"""
Автотесты для проверки работы системы
"""
import sys
import time

try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, OperationFailure
except ImportError:
    print("Ошибка: модуль pymongo не установлен")
    print("\nДля установки используйте виртуальное окружение (рекомендуется):")
    print("  ./setup_env.sh")
    print("  source venv/bin/activate")
    print("\nИли установите с флагом (не рекомендуется):")
    print("  pip3 install --break-system-packages pymongo==4.6.1")
    sys.exit(1)

class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
    
    def test(self, name, func):
        """Запуск теста"""
        try:
            print(f"\n[ТЕСТ] {name}...")
            result = func()
            if result:
                print(f"[✓] {name} - ПРОЙДЕН")
                self.passed += 1
            else:
                print(f"[✗] {name} - ПРОВАЛЕН")
                self.failed += 1
        except Exception as e:
            print(f"[✗] {name} - ОШИБКА: {e}")
            self.failed += 1
    
    def test_db_connection(self, db_num, user, password):
        """Тест подключения к БД"""
        port = 27016 + db_num
        try:
            client = MongoClient(
                host='localhost',
                port=port,
                username=user,
                password=password,
                authSource=f'db{db_num}',
                serverSelectionTimeoutMS=3000
            )
            db = client[f'db{db_num}']
            db.command('ping')
            return True
        except:
            return False
    
    def test_db_documents(self, db_num, user, password):
        """Тест наличия документов в БД"""
        port = 27016 + db_num
        try:
            client = MongoClient(
                host='localhost',
                port=port,
                username=user,
                password=password,
                authSource=f'db{db_num}',
                serverSelectionTimeoutMS=3000
            )
            db = client[f'db{db_num}']
            count = db.documents.count_documents({})
            return count >= 2
        except:
            return False
    
    def test_replica_connection(self, port, user, password):
        """Тест подключения к реплике"""
        uri = f"mongodb://{user}:{password}@localhost:{port}/blockchain?authSource=admin"
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            client.admin.command('ping')
            return True
        except:
            return False
    
    def test_replica_blocks(self, port, user, password):
        """Тест наличия блоков в реплике"""
        uri = f"mongodb://{user}:{password}@localhost:{port}/blockchain?authSource=admin"
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            db = client['blockchain']
            count = db.blocks.count_documents({})
            return count > 0
        except:
            return False
    
    def test_replica_sync(self):
        """Тест синхронизации реплик"""
        replicas = [
            (27020, 'replica_admin1', 'replicapass1'),
            (27021, 'replica_admin2', 'replicapass2'),
            (27022, 'replica_admin3', 'replicapass3')
        ]
        
        block_counts = []
        for port, user, password in replicas:
            uri = f"mongodb://{user}:{password}@localhost:{port}/blockchain?authSource=admin"
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=3000)
                db = client['blockchain']
                count = db.blocks.count_documents({})
                block_counts.append(count)
            except:
                return False
        
        # Все реплики должны иметь одинаковое количество блоков
        return len(set(block_counts)) == 1 and block_counts[0] > 0
    
    def run_all_tests(self):
        """Запуск всех тестов"""
        print("=" * 60)
        print("ЗАПУСК АВТОТЕСТОВ")
        print("=" * 60)
        
        # Тесты подключения к основным БД
        for db_num in [1, 2, 3]:
            self.test(f"Подключение к DB{db_num} (user1)", 
                     lambda n=db_num: self.test_db_connection(n, f'user1_db{n}', 'password1'))
            self.test(f"Подключение к DB{db_num} (user2)", 
                     lambda n=db_num: self.test_db_connection(n, f'user2_db{n}', 'password2'))
            self.test(f"Документы в DB{db_num}", 
                     lambda n=db_num: self.test_db_documents(n, f'user1_db{n}', 'password1'))
        
        # Тесты реплик
        replicas = [
            (27020, 'replica_admin1', 'replicapass1', 'replica1'),
            (27021, 'replica_admin2', 'replicapass2', 'replica2'),
            (27022, 'replica_admin3', 'replicapass3', 'replica3')
        ]
        
        for port, user, password, name in replicas:
            self.test(f"Подключение к {name}", 
                     lambda p=port, u=user, pw=password: self.test_replica_connection(p, u, pw))
            self.test(f"Блоки в {name}", 
                     lambda p=port, u=user, pw=password: self.test_replica_blocks(p, u, pw))
        
        # Тест синхронизации
        self.test("Синхронизация всех реплик", self.test_replica_sync)
        
        # Итоги
        print("\n" + "=" * 60)
        print("РЕЗУЛЬТАТЫ ТЕСТОВ")
        print("=" * 60)
        print(f"Пройдено: {self.passed}")
        print(f"Провалено: {self.failed}")
        print(f"Всего: {self.passed + self.failed}")
        print("=" * 60)
        
        return self.failed == 0

if __name__ == '__main__':
    # Небольшая задержка для готовности системы
    print("Ожидание готовности системы...")
    time.sleep(5)
    
    runner = TestRunner()
    success = runner.run_all_tests()
    
    sys.exit(0 if success else 1)

