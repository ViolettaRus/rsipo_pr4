// Инициализация базы данных db2
db = db.getSiblingDB('db2');

// Создание пользователей (с проверкой существования)
try {
  db.createUser({
    user: 'user1_db2',
    pwd: 'password1',
    roles: [
      { role: 'readWrite', db: 'db2' }
    ]
  });
  print('Пользователь user1_db2 создан');
} catch (e) {
  if (e.code === 51003) { // User already exists
    print('Пользователь user1_db2 уже существует');
  } else {
    throw e;
  }
}

try {
  db.createUser({
    user: 'user2_db2',
    pwd: 'password2',
    roles: [
      { role: 'read', db: 'db2' }
    ]
  });
  print('Пользователь user2_db2 создан');
} catch (e) {
  if (e.code === 51003) { // User already exists
    print('Пользователь user2_db2 уже существует');
  } else {
    throw e;
  }
}

// Переключение на db2 для работы
db = db.getSiblingDB('db2');

// Проверка существования документов
var docCount = db.documents.countDocuments({});
if (docCount === 0) {
  // Создание коллекции и вставка документов со случайными данными
  db.documents.insertMany([
  {
    _id: ObjectId(),
    title: 'Документ 1 из DB2',
    content: 'Случайные данные: ' + Math.random().toString(36).substring(7),
    timestamp: new Date(),
    value: Math.floor(Math.random() * 1000),
    metadata: {
      author: 'user1_db2',
      version: 1,
      tags: ['tag1', 'tag2', 'random']
    }
  },
  {
    _id: ObjectId(),
    title: 'Документ 2 из DB2',
    content: 'Еще случайные данные: ' + Math.random().toString(36).substring(7),
    timestamp: new Date(),
    value: Math.floor(Math.random() * 1000),
    metadata: {
      author: 'user2_db2',
      version: 1,
      tags: ['tag3', 'tag4', 'random']
    }
  }
  ]);
  print('Создано документов: 2');
} else {
  print('Документы уже существуют (' + docCount + ' документов)');
}

print('База данных db2 инициализирована');
print('Пользователей: 2');

