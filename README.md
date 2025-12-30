# Система нереляционных СУБД с блокчейн-репликацией

Проект для развертывания нереляционных СУБД (MongoDB) с настройкой доступа, репликацией и блокчейн-логикой синхронизации данных.

## 📚 Документация

- **[ПО_РИСУНКАМ.md](ПО_РИСУНКАМ.md)** - Подробное описание выполнения каждого этапа по рисункам с командами и примерами вывода
- **[QUICKSTART.md](QUICKSTART.md)** - Быстрый старт для начала работы

## Структура проекта

```
pr4/
├── docker-compose.yml          # Конфигурация Docker контейнеров
├── init-scripts/               # Скрипты инициализации БД
│   ├── init-db1.js
│   ├── init-db2.js
│   └── init-db3.js
├── blockchain-sync/            # Сервис блокчейн-репликации
│   ├── sync_service.py
│   └── requirements.txt
├── scripts/                    # Утилиты для работы с БД
│   ├── view_db.py             # Просмотр своей БД
│   ├── read_cross_db.py       # Чтение из другой БД
│   ├── init_replicas.py       # Инициализация реплик
│   ├── migrate_data.py        # Миграция данных
│   ├── simulate_update.py     # Симуляция обновления блока
│   ├── autotests.py           # Автотесты
│   ├── check_status.py        # Проверка статуса
│   └── reinit_dbs.sh          # Переинициализация БД
├── setup_env.sh               # Настройка виртуального окружения
├── run_workflow.sh            # Автоматический запуск всех этапов
└── README.md
```

## Требования

- Docker и Docker Compose
- Python 3.11+ (для локальных скриптов)
- pymongo (устанавливается автоматически в контейнере)

## Установка зависимостей

Для работы локальных скриптов установите зависимости. На macOS рекомендуется использовать виртуальное окружение:

### Автоматическая настройка (рекомендуется)

```bash
./setup_env.sh
source venv/bin/activate
```

### Ручная настройка

```bash
# Создание виртуального окружения
python3 -m venv venv

# Активация виртуального окружения
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

После активации виртуального окружения все команды `python3` можно заменить на `python`.

**Альтернативный вариант** (установка с обходом защиты macOS, не рекомендуется):
```bash
pip3 install --break-system-packages -r requirements.txt
```

**Примечание:** На macOS с новыми версиями Python установка пакетов в системное окружение заблокирована. Рекомендуется использовать виртуальное окружение.

**Примечание:** После активации виртуального окружения (`source venv/bin/activate`) используйте `python` вместо `python3` в командах.

## Быстрый старт

### Автоматический запуск всех этапов

Для автоматического выполнения всех этапов используйте:

```bash
./run_workflow.sh
```

Этот скрипт выполнит все этапы последовательно.

### Ручной запуск

### 1. Запуск кластера

```bash
docker-compose up -d
```

Это запустит:
- 3 основные базы данных (mongodb1, mongodb2, mongodb3)
- 3 реплики (replica1, replica2, replica3)
- Сервис блокчейн-синхронизации

### 2. Инициализация СУБД и наполнение

Инициализация всех баз данных одной командой:

```bash
./scripts/init_all_dbs.sh
```

Или по отдельности:

```bash
docker exec mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin --eval "$(cat init-scripts/init-db1.js)"
docker exec mongodb2 mongosh -u admin2 -p adminpass2 --authenticationDatabase admin --eval "$(cat init-scripts/init-db2.js)"
docker exec mongodb3 mongosh -u admin3 -p adminpass3 --authenticationDatabase admin --eval "$(cat init-scripts/init-db3.js)"
```

В каждой БД создаются:
- 2 пользователя (user1 с правами readWrite, user2 с правами read)
- 2 документа со случайными данными

Проверка инициализации:
```bash
# Просмотр DB1
python3 scripts/view_db.py 1 user1_db1 password1

# Просмотр DB2
python3 scripts/view_db.py 2 user1_db2 password1

# Просмотр DB3
python3 scripts/view_db.py 3 user1_db3 password1
```

**Важно:** При использовании `mongosh` напрямую нужно указывать имя базы данных после `--authenticationDatabase`:

```bash
# Правильно:
docker exec mongodb1 mongosh -u user1_db1 -p password1 --authenticationDatabase db1 db1 --eval "db.documents.find().pretty()"

# Неправильно (будет ошибка авторизации):
docker exec mongodb1 mongosh -u user1_db1 -p password1 --authenticationDatabase db1 --eval "db.documents.find().pretty()"
```

### 3. Просмотр только своей СУБД

Каждый пользователь может просматривать только свою БД:

```bash
# Пользователь 1 из DB1 может видеть только DB1
python3 scripts/view_db.py 1 user1_db1 password1

# Пользователь 2 из DB1 (только чтение)
python3 scripts/view_db.py 1 user2_db1 password2
```

### 4. Чтение данных из одной СУБД в другую

```bash
# Чтение данных из DB1 в контексте DB2
python3 scripts/read_cross_db.py 1 2 user1_db1 password1

# Чтение данных из DB2 в контексте DB3
python3 scripts/read_cross_db.py 2 3 user1_db2 password1
```

### 5. Инициализация реплик

```bash
python3 scripts/init_replicas.py
```

### 6. Миграция данных из СУБД в реплики

**Важно:** Сервис `blockchain-sync` автоматически мигрирует данные при запуске. Если нужно выполнить миграцию вручную:

```bash
python3 scripts/migrate_data.py
```

**Примечание:** При локальном запуске скрипта могут возникать проблемы с подключением pymongo к MongoDB из-за ограничений совместимости. Сервис `blockchain-sync` внутри Docker контейнера работает нормально и автоматически выполняет миграцию при старте.

Это создаст блоки в блокчейне со всеми данными из основных БД и синхронизирует их во все реплики.

### 7. Симуляция обновления блока

```bash
python3 scripts/simulate_update.py
```

Это создаст новый блок с обновлением и синхронизирует его во все реплики. После выполнения можно проверить, что данные обновились на всех репликах.

### 8. Запуск автотестов

```bash
python3 scripts/autotests.py
```

Автотесты проверяют:
- Подключение ко всем БД
- Наличие документов в БД
- Подключение к репликам
- Наличие блоков в репликах
- Синхронизацию всех реплик

## Учетные данные

### Основные БД

**DB1:**
- Админ: admin1 / adminpass1
- Пользователь 1: user1_db1 / password1 (readWrite)
- Пользователь 2: user2_db1 / password2 (read)

**DB2:**
- Админ: admin2 / adminpass2
- Пользователь 1: user1_db2 / password1 (readWrite)
- Пользователь 2: user2_db2 / password2 (read)

**DB3:**
- Админ: admin3 / adminpass3
- Пользователь 1: user1_db3 / password1 (readWrite)
- Пользователь 2: user2_db3 / password2 (read)

### Реплики

- replica1: replica_admin1 / replicapass1 (порт 27020)
- replica2: replica_admin2 / replicapass2 (порт 27021)
- replica3: replica_admin3 / replicapass3 (порт 27022)

## Прямое подключение к БД

### MongoDB Shell

```bash
# Подключение к DB1 (правильный способ - указать базу данных)
docker exec -it mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin db1

# Или для пользователя
docker exec -it mongodb1 mongosh -u user1_db1 -p password1 --authenticationDatabase db1 db1

# Подключение к реплике
docker exec -it replica1 mongosh -u replica_admin1 -p replicapass1 --authenticationDatabase admin blockchain
```

**Важно:** После `--authenticationDatabase` нужно указать имя базы данных, иначе mongosh подключится к базе `test` по умолчанию, и возникнет ошибка авторизации.

### Python

```python
from pymongo import MongoClient

# Подключение к DB1
client = MongoClient('mongodb://user1_db1:password1@localhost:27017/db1?authSource=db1')
db = client['db1']
documents = db.documents.find()
```

## Блокчейн-логика

Сервис `blockchain-sync` реализует блокчейн-логику:

1. **Создание блоков**: Каждое изменение данных создает новый блок с транзакциями
2. **Хеширование**: Каждый блок имеет хеш, вычисленный на основе его содержимого
3. **Цепочка**: Блоки связаны через previous_hash
4. **Консенсус**: Блоки добавляются во все реплики одновременно
5. **Синхронизация**: Периодическая проверка синхронизации всех реплик

## Переинициализация баз данных

Если нужно полностью переинициализировать БД (удалить всех пользователей и документы):

```bash
./scripts/reinit_dbs.sh
```

Или вручную очистить и переинициализировать:

```bash
# Остановка системы
docker-compose down -v

# Запуск заново
docker-compose up -d

# Инициализация (скрипты теперь проверяют существование)
docker exec mongodb1 mongosh -u admin1 -p adminpass1 --authenticationDatabase admin --eval "$(cat init-scripts/init-db1.js)"
docker exec mongodb2 mongosh -u admin2 -p adminpass2 --authenticationDatabase admin --eval "$(cat init-scripts/init-db2.js)"
docker exec mongodb3 mongosh -u admin3 -p adminpass3 --authenticationDatabase admin --eval "$(cat init-scripts/init-db3.js)"
```

**Примечание:** Скрипты инициализации теперь проверяют существование пользователей и документов, поэтому их можно запускать повторно без ошибок.

## Проверка зависимостей

Перед использованием Python-скриптов убедитесь, что установлены зависимости:

```bash
# Проверка и установка зависимостей
python3 scripts/check_dependencies.py
```

Или установите вручную (с обходом защиты macOS, не рекомендуется):
```bash
pip3 install --break-system-packages pymongo==4.6.1
```

Или используйте виртуальное окружение:
```bash
./setup_env.sh
source venv/bin/activate
```

## Проверка статуса

Для быстрой проверки статуса всех компонентов:

```bash
python3 scripts/check_status.py
```

## Остановка системы

```bash
docker-compose down
```

Для полной очистки данных:
```bash
docker-compose down -v
```

## Устранение неполадок

1. **Контейнеры не запускаются**: Проверьте, что порты 27017-27022 свободны
2. **Ошибки подключения**: Убедитесь, что контейнеры полностью запустились (подождите 10-15 секунд)
3. **Ошибки аутентификации**: Проверьте правильность учетных данных
4. **Реплики не синхронизируются**: Проверьте логи `blockchain-sync`: `docker logs blockchain-sync`
5. **Ошибка "User already exists"**: Скрипты инициализации теперь обрабатывают это автоматически. Для полной переинициализации используйте `./scripts/reinit_dbs.sh`
6. **Ошибка "not authorized on test"**: При использовании `mongosh` обязательно указывайте имя базы данных после `--authenticationDatabase`. Например: `mongosh -u user1_db1 -p password1 --authenticationDatabase db1 db1`

## Логи

```bash
# Логи всех сервисов
docker-compose logs

# Логи конкретного сервиса
docker logs mongodb1
docker logs blockchain-sync
```
