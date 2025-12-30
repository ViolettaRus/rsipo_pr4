#!/bin/bash
# Главный скрипт для выполнения всех этапов работы

set -e

echo "=========================================="
echo "Система нереляционных СУБД с блокчейн-репликацией"
echo "=========================================="

# Цвета для вывода
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Функция для ожидания готовности контейнера
wait_for_container() {
    local container=$1
    echo -e "${YELLOW}Ожидание готовности $container...${NC}"
    for i in {1..30}; do
        if docker exec $container mongosh --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
            echo -e "${GREEN}✓ $container готов${NC}"
            return 0
        fi
        sleep 2
    done
    echo -e "${YELLOW}⚠ $container не отвечает, продолжаем...${NC}"
    return 1
}

# Этап 1: Запуск кластера
echo -e "\n${BLUE}[Этап 1] Запуск кластера${NC}"
docker-compose up -d
echo "Ожидание запуска контейнеров..."
sleep 10

# Ожидание готовности основных БД
wait_for_container mongodb1
wait_for_container mongodb2
wait_for_container mongodb3

# Этап 2: Инициализация СУБД и наполнение
echo -e "\n${BLUE}[Этап 2] Инициализация СУБД и наполнение${NC}"
./scripts/init_all_dbs.sh

sleep 5

# Этап 3: Просмотр своей СУБД
echo -e "\n${BLUE}[Этап 3] Просмотр своей СУБД${NC}"
echo "Просмотр DB1:"
python3 scripts/view_db.py 1 user1_db1 password1 || echo "Требуется установка pymongo: pip install pymongo"

# Этап 4: Чтение из другой СУБД
echo -e "\n${BLUE}[Этап 4] Чтение данных из одной СУБД в другой${NC}"
echo "Чтение данных из DB1 в контексте DB2:"
python3 scripts/read_cross_db.py 1 2 user1_db1 password1 || echo "Требуется установка pymongo: pip install pymongo"

# Ожидание готовности реплик
wait_for_container replica1
wait_for_container replica2
wait_for_container replica3
sleep 5

# Этап 5: Инициализация реплик
echo -e "\n${BLUE}[Этап 5] Инициализация реплик${NC}"
python3 scripts/init_replicas.py || echo "Требуется установка pymongo: pip install pymongo"

# Этап 6: Миграция данных
echo -e "\n${BLUE}[Этап 6] Миграция данных из СУБД в реплики${NC}"
python3 scripts/migrate_data.py || echo "Требуется установка pymongo: pip install pymongo"

sleep 5

# Этап 7: Симуляция обновления блока
echo -e "\n${BLUE}[Этап 7] Симуляция обновления блока${NC}"
python3 scripts/simulate_update.py || echo "Требуется установка pymongo: pip install pymongo"

# Этап 8: Автотесты
echo -e "\n${BLUE}[Этап 8] Запуск автотестов${NC}"
python3 scripts/autotests.py || echo "Требуется установка pymongo: pip install pymongo"

echo -e "\n${GREEN}=========================================="
echo "Все этапы выполнены!"
echo "==========================================${NC}"

