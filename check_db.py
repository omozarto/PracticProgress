import sqlite3

# Подключаемся к нашей базе
conn = sqlite3.connect("dummyjson.db")
cursor = conn.cursor()

print("--- 1. Количество записей в таблицах ---")
tables = ["users", "products", "posts", "comments"]
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"Таблица {table}: {count} записей")

print("\n--- 2. Проверка целостности (должно быть 0) ---")
# Проверяем, есть ли посты, у которых нет автора в таблице users
cursor.execute("SELECT COUNT(*) FROM posts WHERE userId NOT IN (SELECT id FROM users)")
print("Посты без пользователя:", cursor.fetchone()[0])

# Проверяем, есть ли комментарии без поста
cursor.execute("SELECT COUNT(*) FROM comments WHERE postId NOT IN (SELECT id FROM posts)")
print("Комментарии без поста:", cursor.fetchone()[0])

# Проверяем, есть ли комментарии без пользователя
cursor.execute("SELECT COUNT(*) FROM comments WHERE userId NOT IN (SELECT id FROM users)")
print("Комментарии без пользователя:", cursor.fetchone()[0])

conn.close()