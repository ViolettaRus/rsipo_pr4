#!/usr/bin/env python3
"""
Сервис блокчейн-репликации для синхронизации данных между основными БД и репликами
"""
import os
import time
import hashlib
import json
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BlockchainReplicator:
    def __init__(self):
        # Определяем, работаем ли мы внутри Docker (есть переменная HOSTNAME) или локально
        # Для локального запуска используем localhost с проброшенными портами
        # Для Docker используем имена контейнеров
        
        # Подключения к основным БД (порты: 27017, 27018, 27019)
        db1_uri = os.getenv('MONGODB1_URI', 'mongodb://admin1:adminpass1@localhost:27017/db1?authSource=admin')
        db2_uri = os.getenv('MONGODB2_URI', 'mongodb://admin2:adminpass2@localhost:27018/db2?authSource=admin')
        db3_uri = os.getenv('MONGODB3_URI', 'mongodb://admin3:adminpass3@localhost:27019/db3?authSource=admin')
        
        self.db1_client = MongoClient(db1_uri)
        self.db2_client = MongoClient(db2_uri)
        self.db3_client = MongoClient(db3_uri)
        
        # Подключения к репликам (порты: 27020, 27021, 27022)
        replica1_uri = os.getenv('REPLICA1_URI', 'mongodb://replica_admin1:replicapass1@localhost:27020/blockchain?authSource=admin')
        replica2_uri = os.getenv('REPLICA2_URI', 'mongodb://replica_admin2:replicapass2@localhost:27021/blockchain?authSource=admin')
        replica3_uri = os.getenv('REPLICA3_URI', 'mongodb://replica_admin3:replicapass3@localhost:27022/blockchain?authSource=admin')
        
        self.replica1_client = MongoClient(replica1_uri)
        self.replica2_client = MongoClient(replica2_uri)
        self.replica3_client = MongoClient(replica3_uri)
        
        # Инициализация реплик
        self.init_replicas()
        
    def init_replicas(self):
        """Инициализация реплик с созданием пользователей и структур"""
        replicas = [
            (self.replica1_client, 'replica_admin1', 'replicapass1'),
            (self.replica2_client, 'replica_admin2', 'replicapass2'),
            (self.replica3_client, 'replica_admin3', 'replicapass3')
        ]
        
        for client, admin_user, admin_pass in replicas:
            try:
                db = client['blockchain']
                # Создание коллекций для блокчейна
                if 'blocks' not in db.list_collection_names():
                    db.create_collection('blocks')
                if 'chain' not in db.list_collection_names():
                    db.create_collection('chain')
                logger.info(f"Инициализирована реплика: {admin_user}")
            except Exception as e:
                logger.error(f"Ошибка инициализации реплики {admin_user}: {e}")
    
    def calculate_hash(self, block_data):
        """Вычисление хеша блока"""
        block_string = json.dumps(block_data, sort_keys=True, default=str)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def create_block(self, transactions, previous_hash=None):
        """Создание нового блока"""
        block = {
            'index': self.get_next_block_index(),
            'timestamp': datetime.utcnow().isoformat(),
            'transactions': transactions,
            'previous_hash': previous_hash or self.get_last_block_hash(),
            'nonce': 0
        }
        block['hash'] = self.calculate_hash(block)
        return block
    
    def get_next_block_index(self):
        """Получение следующего индекса блока"""
        max_index = 0
        for client in [self.replica1_client, self.replica2_client, self.replica3_client]:
            try:
                db = client['blockchain']
                last_block = db.blocks.find_one(sort=[('index', -1)])
                if last_block and last_block.get('index', 0) > max_index:
                    max_index = last_block.get('index', 0)
            except:
                pass
        return max_index + 1
    
    def get_last_block_hash(self):
        """Получение хеша последнего блока"""
        for client in [self.replica1_client, self.replica2_client, self.replica3_client]:
            try:
                db = client['blockchain']
                last_block = db.blocks.find_one(sort=[('index', -1)])
                if last_block:
                    return last_block.get('hash', '0')
            except:
                pass
        return '0'
    
    def migrate_data_to_replicas(self):
        """Миграция данных из основных БД в реплики"""
        logger.info("Начало миграции данных в реплики...")
        
        databases = [
            (self.db1_client, 'db1'),
            (self.db2_client, 'db2'),
            (self.db3_client, 'db3')
        ]
        
        all_transactions = []
        
        for client, db_name in databases:
            try:
                db = client[db_name]
                documents = list(db.documents.find())
                
                for doc in documents:
                    # Преобразование ObjectId в строку для JSON
                    doc['_id'] = str(doc['_id'])
                    doc['source_db'] = db_name
                    
                    transaction = {
                        'type': 'migrate',
                        'source': db_name,
                        'data': doc,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    all_transactions.append(transaction)
                    
                logger.info(f"Мигрировано {len(documents)} документов из {db_name}")
            except Exception as e:
                logger.error(f"Ошибка миграции из {db_name}: {e}")
        
        # Создание блока с транзакциями миграции
        if all_transactions:
            block = self.create_block(all_transactions)
            self.add_block_to_all_replicas(block)
            logger.info(f"Создан блок миграции с {len(all_transactions)} транзакциями")
    
    def add_block_to_all_replicas(self, block):
        """Добавление блока во все реплики (консенсус)"""
        replicas = [
            (self.replica1_client, 'replica1'),
            (self.replica2_client, 'replica2'),
            (self.replica3_client, 'replica3')
        ]
        
        success_count = 0
        for client, replica_name in replicas:
            try:
                db = client['blockchain']
                db.blocks.insert_one(block.copy())
                # Обновление цепочки
                db.chain.update_one(
                    {'index': block['index']},
                    {'$set': block},
                    upsert=True
                )
                success_count += 1
                logger.info(f"Блок добавлен в {replica_name}")
            except Exception as e:
                logger.error(f"Ошибка добавления блока в {replica_name}: {e}")
        
        if success_count == len(replicas):
            logger.info("Консенсус достигнут: блок добавлен во все реплики")
        else:
            logger.warning(f"Консенсус частичный: блок добавлен в {success_count}/{len(replicas)} реплик")
    
    def simulate_block_update(self, new_data):
        """Симуляция обновления блока с новыми данными"""
        logger.info("Симуляция обновления блока...")
        
        transaction = {
            'type': 'update',
            'data': new_data,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        block = self.create_block([transaction])
        self.add_block_to_all_replicas(block)
        
        # Проверка синхронизации
        self.verify_replica_sync()
    
    def verify_replica_sync(self):
        """Проверка синхронизации всех реплик"""
        logger.info("Проверка синхронизации реплик...")
        
        replicas = [
            (self.replica1_client, 'replica1'),
            (self.replica2_client, 'replica2'),
            (self.replica3_client, 'replica3')
        ]
        
        block_counts = []
        for client, replica_name in replicas:
            try:
                db = client['blockchain']
                count = db.blocks.count_documents({})
                block_counts.append(count)
                logger.info(f"{replica_name}: {count} блоков")
            except Exception as e:
                logger.error(f"Ошибка проверки {replica_name}: {e}")
        
        if len(set(block_counts)) == 1:
            logger.info("✓ Все реплики синхронизированы")
        else:
            logger.warning("⚠ Реплики не синхронизированы")
    
    def run(self):
        """Основной цикл работы сервиса"""
        logger.info("Сервис блокчейн-репликации запущен")
        
        # Ожидание готовности БД
        time.sleep(10)
        
        # Первоначальная миграция
        self.migrate_data_to_replicas()
        
        # Периодическая проверка синхронизации
        while True:
            time.sleep(30)
            self.verify_replica_sync()


if __name__ == '__main__':
    replicator = BlockchainReplicator()
    replicator.run()

