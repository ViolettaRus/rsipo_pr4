#!/usr/bin/env python3
"""
Скрипт для просмотра данных в своей БД (с проверкой доступа)
"""
import sys
import subprocess
import json

def view_database(db_number, username, password):
    """Просмотр данных в указанной БД"""
    try:
        # Используем mongosh через subprocess, так как pymongo имеет проблемы
        # с аутентификацией в некоторых конфигурациях
        container_name = f'mongodb{db_number}'
        
        # Команда для получения документов через mongosh
        cmd = [
            'docker', 'exec', container_name,
            'mongosh',
            '-u', username,
            '-p', password,
            '--authenticationDatabase', f'db{db_number}',
            f'db{db_number}',
            '--quiet',
            '--eval', 'JSON.stringify(db.documents.find().toArray())'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode != 0:
            print(f"Ошибка доступа к БД: {result.stderr}")
            print(f"\nПроверьте:")
            print(f"  1. Что контейнер {container_name} запущен: docker ps | grep {container_name}")
            print(f"  2. Что пользователь {username} создан в БД")
            print(f"  3. Правильность пароля")
            return
        
        # Парсинг JSON результата
        try:
            output = result.stdout.strip()
            if not output or output == 'null':
                print(f"\n=== База данных DB{db_number} ===")
                print(f"Пользователь: {username}\n")
                print("Документы не найдены")
                return
            
            documents = json.loads(output)
            
            print(f"\n=== База данных DB{db_number} ===")
            print(f"Пользователь: {username}\n")
            
            if documents:
                print(f"Найдено документов: {len(documents)}\n")
                for i, doc in enumerate(documents, 1):
                    print(f"Документ {i}:")
                    # Обработка _id
                    doc_id = doc.get('_id', 'N/A')
                    if isinstance(doc_id, dict):
                        doc_id = doc_id.get('$oid', str(doc_id))
                    print(f"  ID: {doc_id}")
                    print(f"  Заголовок: {doc.get('title', 'N/A')}")
                    print(f"  Содержание: {doc.get('content', 'N/A')}")
                    print(f"  Значение: {doc.get('value', 'N/A')}")
                    # Обработка timestamp
                    timestamp = doc.get('timestamp', 'N/A')
                    if isinstance(timestamp, dict):
                        timestamp = timestamp.get('$date', timestamp)
                    print(f"  Время: {timestamp}")
                    print()
            else:
                print("Документы не найдены")
                
        except json.JSONDecodeError as e:
            print(f"Ошибка парсинга результата: {e}")
            print(f"Вывод: {result.stdout}")
            
    except subprocess.TimeoutExpired:
        print("Ошибка: превышено время ожидания подключения")
    except FileNotFoundError:
        print("Ошибка: docker не найден. Убедитесь, что Docker установлен и доступен")
    except Exception as e:
        print(f"Ошибка доступа к БД: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print("Использование: python view_db.py <номер_бд> <username> <password>")
        print("Пример: python view_db.py 1 user1_db1 password1")
        sys.exit(1)
    
    db_num = int(sys.argv[1])
    user = sys.argv[2]
    pwd = sys.argv[3]
    
    view_database(db_num, user, pwd)

