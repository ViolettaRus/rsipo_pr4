#!/bin/bash
# Скрипт для инициализации всех баз данных одной командой

echo "=========================================="
echo "Инициализация всех баз данных"
echo "=========================================="
echo ""

# Проверка готовности контейнеров
echo "Проверка готовности контейнеров..."
ready=false
for i in {1..15}; do
    if docker exec mongodb1 mongosh --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
        echo "✓ Контейнеры готовы"
        ready=true
        break
    fi
    sleep 2
done

if [ "$ready" = false ]; then
    echo "⚠ Контейнеры могут быть еще не готовы, продолжаем..."
fi

echo ""
echo "Инициализация DB1..."
if docker exec mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin --eval "$(cat init-scripts/init-db1.js)" 2>&1 | grep -E "(База данных|Пользователь|Документ|уже существует)"; then
    echo "✓ DB1 инициализирована"
else
    echo "⚠ DB1: возможны ошибки (проверьте логи)"
fi

echo ""
echo "Инициализация DB2..."
if docker exec mongodb2 mongosh -u admin2 -p adminpass2 --authenticationDatabase admin --eval "$(cat init-scripts/init-db2.js)" 2>&1 | grep -E "(База данных|Пользователь|Документ|уже существует)"; then
    echo "✓ DB2 инициализирована"
else
    echo "⚠ DB2: возможны ошибки (проверьте логи)"
fi

echo ""
echo "Инициализация DB3..."
if docker exec mongodb3 mongosh -u admin3 -p adminpass3 --authenticationDatabase admin --eval "$(cat init-scripts/init-db3.js)" 2>&1 | grep -E "(База данных|Пользователь|Документ|уже существует)"; then
    echo "✓ DB3 инициализирована"
else
    echo "⚠ DB3: возможны ошибки (проверьте логи)"
fi

echo ""
echo "=========================================="
echo "Инициализация завершена!"
echo "=========================================="
echo ""
echo "Проверка созданных документов:"
echo ""

# Проверка документов в каждой БД
for db_num in 1 2 3; do
    count=$(docker exec mongodb${db_num} mongosh -u admin${db_num} -p adminpass${db_num} --authenticationDatabase admin --quiet --eval "db.getSiblingDB('db${db_num}').documents.countDocuments({})" 2>/dev/null || echo "0")
    echo "  DB${db_num}: ${count} документов"
done

echo ""
echo "Для просмотра документов используйте:"
echo "  python3 scripts/view_db.py 1 user1_db1 password1"
echo "  python3 scripts/view_db.py 2 user1_db2 password1"
echo "  python3 scripts/view_db.py 3 user1_db3 password1"

