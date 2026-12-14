import sqlite3

def check():
    conn = sqlite3.connect("dummyjson.db")
    cursor = conn.cursor()

    print("--- 1. Количество записей ---")
    tables = ["users", "products", "posts", "comments", "categories", "tags", "carts", "todos"]
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}: {cursor.fetchone()[0]}")

    print("\n--- 2. Проверка целостности (LEFT JOIN) ---")
    # Ищем посты, у которых нет автора (userId отсутствует в users)
    cursor.execute("""
        SELECT COUNT(*) FROM posts 
        LEFT JOIN users ON posts.userId = users.id 
        WHERE users.id IS NULL
    """)
    print("Посты без пользователя (LEFT JOIN):", cursor.fetchone()[0])

    # Ищем продукты без категории
    cursor.execute("""
        SELECT COUNT(*) FROM products 
        LEFT JOIN categories ON products.category_id = categories.id 
        WHERE categories.id IS NULL
    """)
    print("Продукты без категории (LEFT JOIN):", cursor.fetchone()[0])

    print("\n--- 3. Выборка с JOIN (Посты с именами авторов) ---")
    cursor.execute("""
        SELECT posts.id, posts.title, users.firstName, users.lastName 
        FROM posts 
        JOIN users ON posts.userId = users.id 
        LIMIT 5
    """)
    for row in cursor.fetchall():
        print(f"ID: {row[0]} | {row[1][:30]}... | Автор: {row[2]} {row[3]}")

    print("\n--- 4. Выборка M:N (Продукты и их теги) ---")
    cursor.execute("""
        SELECT products.title, tags.name 
        FROM products 
        JOIN product_tags ON products.id = product_tags.product_id 
        JOIN tags ON product_tags.tag_id = tags.id 
        LIMIT 5
    """)
    for row in cursor.fetchall():
        print(f"Продукт: {row[0][:20]}... | Тег: {row[1]}")

    conn.close()

if __name__ == "__main__":
    check()