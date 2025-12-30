#!/bin/bash
# Скрипт для полной переинициализации баз данных

set -e

echo "=========================================="
echo "Полная переинициализация баз данных"
echo "=========================================="
echo ""
echo "⚠ ВНИМАНИЕ: Это удалит всех пользователей и документы из БД!"
echo ""
read -p "Продолжить? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Отменено"
    exit 1
fi

echo ""
echo "Очистка и переинициализация DB1..."
docker exec mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin --eval "
db = db.getSiblingDB('db1');
db.dropUser('user1_db1');
db.dropUser('user2_db1');
db.documents.drop();
" 2>/dev/null || echo "Очистка завершена (некоторые элементы могли отсутствовать)"

docker exec mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin --eval "$(cat init-scripts/init-db1.js)"

echo ""
echo "Очистка и переинициализация DB2..."
docker exec mongodb2 mongosh -u admin2 -p adminpass2 --authenticationDatabase admin --eval "
db = db.getSiblingDB('db2');
db.dropUser('user1_db2');
db.dropUser('user2_db2');
db.documents.drop();
" 2>/dev/null || echo "Очистка завершена (некоторые элементы могли отсутствовать)"

docker exec mongodb2 mongosh -u admin2 -p adminpass2 --authenticationDatabase admin --eval "$(cat init-scripts/init-db2.js)"

echo ""
echo "Очистка и переинициализация DB3..."
docker exec mongodb3 mongosh -u admin3 -p adminpass3 --authenticationDatabase admin --eval "
db = db.getSiblingDB('db3');
db.dropUser('user1_db3');
db.dropUser('user2_db3');
db.documents.drop();
" 2>/dev/null || echo "Очистка завершена (некоторые элементы могли отсутствовать)"

docker exec mongodb3 mongosh -u admin3 -p adminpass3 --authenticationDatabase admin --eval "$(cat init-scripts/init-db3.js)"

echo ""
echo "=========================================="
echo "Переинициализация завершена!"
echo "=========================================="

