#!/usr/bin/env python3
"""
Скрипт для симуляции обновления блока
"""
import sys
import os
from datetime import datetime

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

def simulate_update():
    """Симуляция обновления блока"""
    print("Симуляция обновления блока...\n")
    
    new_data = {
        'type': 'test_update',
        'message': 'Тестовое обновление блока',
        'timestamp': datetime.utcnow().isoformat(),
        'test_value': 12345
    }
    
    replicator = BlockchainReplicator()
    replicator.simulate_block_update(new_data)
    
    print("\nОбновление завершено")
    print("Проверка синхронизации всех реплик...")
    replicator.verify_replica_sync()

if __name__ == '__main__':
    simulate_update()

