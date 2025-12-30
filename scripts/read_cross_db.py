#!/usr/bin/env python3
"""
Скрипт для чтения данных из одной БД в другую (кросс-БД доступ)
"""
import sys
import subprocess
import json

def read_cross_database(source_db, target_db, source_user, source_pass):
    """Чтение данных из source_db и отображение в контексте target_db"""
    try:
        container_name = f'mongodb{source_db}'
        
        # Команда для получения документов через mongosh
        cmd = [
            'docker', 'exec', container_name,
            'mongosh',
            '-u', source_user,
            '-p', source_pass,
            '--authenticationDatabase', f'db{source_db}',
            f'db{source_db}',
            '--quiet',
            '--eval', 'JSON.stringify(db.documents.find().toArray())'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode != 0:
            print(f"Ошибка чтения из БД: {result.stderr}")
            print(f"\nПроверьте:")
            print(f"  1. Что контейнер {container_name} запущен")
            print(f"  2. Что пользователь {source_user} создан в БД")
            print(f"  3. Правильность пароля")
            return
        
        # Парсинг JSON результата
        try:
            output = result.stdout.strip()
            if not output or output == 'null':
                print(f"\n=== Чтение данных из DB{source_db} в контексте DB{target_db} ===")
                print(f"Источник: DB{source_db}, Пользователь: {source_user}\n")
                print(f"Документы не найдены в DB{source_db}")
                return
            
            documents = json.loads(output)
            
            print(f"\n=== Чтение данных из DB{source_db} в контексте DB{target_db} ===")
            print(f"Источник: DB{source_db}, Пользователь: {source_user}\n")
            
            if documents:
                print(f"Найдено документов в DB{source_db}: {len(documents)}\n")
                for i, doc in enumerate(documents, 1):
                    print(f"Документ {i} из DB{source_db}:")
                    # Обработка _id
                    doc_id = doc.get('_id', 'N/A')
                    if isinstance(doc_id, dict):
                        doc_id = doc_id.get('$oid', str(doc_id))
                    print(f"  ID: {doc_id}")
                    print(f"  Заголовок: {doc.get('title', 'N/A')}")
                    print(f"  Содержание: {doc.get('content', 'N/A')}")
                    print(f"  Значение: {doc.get('value', 'N/A')}")
                    print()
            else:
                print(f"Документы не найдены в DB{source_db}")
                
        except json.JSONDecodeError as e:
            print(f"Ошибка парсинга результата: {e}")
            print(f"Вывод: {result.stdout}")
            
    except subprocess.TimeoutExpired:
        print("Ошибка: превышено время ожидания подключения")
    except FileNotFoundError:
        print("Ошибка: docker не найден. Убедитесь, что Docker установлен и доступен")
    except Exception as e:
        print(f"Ошибка чтения из БД: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 5:
        print("Использование: python read_cross_db.py <source_db> <target_db> <source_user> <source_pass>")
        print("Пример: python read_cross_db.py 1 2 user1_db1 password1")
        sys.exit(1)
    
    source = int(sys.argv[1])
    target = int(sys.argv[2])
    user = sys.argv[3]
    pwd = sys.argv[4]
    
    read_cross_database(source, target, user, pwd)

