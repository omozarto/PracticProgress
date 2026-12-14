import sqlite3
import os

def init_db(conn):
    conn.execute("PRAGMA foreign_keys = ON;")
    
    # 1. Таблица users (только базовые поля)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT, maidenName TEXT, age INTEGER, 
        gender TEXT, email TEXT UNIQUE, phone TEXT, username TEXT UNIQUE, birthDate TEXT, 
        image TEXT, bloodGroup TEXT, height INTEGER, weight REAL, eyeColor TEXT, 
        ip TEXT, macAddress TEXT, university TEXT, ein TEXT, ssn TEXT, userAgent TEXT, role TEXT
    );
    """)
    
    # 2. Связанные таблицы пользователей (1:1)
    conn.execute("""CREATE TABLE IF NOT EXISTS user_addresses (user_id INTEGER PRIMARY KEY, address TEXT, city TEXT, state TEXT, country TEXT, postalCode TEXT, lat REAL, lng REAL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);""")
    conn.execute("""CREATE TABLE IF NOT EXISTS user_banks (user_id INTEGER PRIMARY KEY, cardExpire TEXT, cardNumber TEXT, cardType TEXT, currency TEXT, iban TEXT, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);""")
    conn.execute("""CREATE TABLE IF NOT EXISTS user_companies (user_id INTEGER PRIMARY KEY, name TEXT, department TEXT, title TEXT, address TEXT, city TEXT, state TEXT, country TEXT, postalCode TEXT, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);""")
    conn.execute("""CREATE TABLE IF NOT EXISTS user_hair (user_id INTEGER PRIMARY KEY, color TEXT, type TEXT, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);""")
    
    # 3. Справочники
    conn.execute("CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY, name TEXT UNIQUE);")
    conn.execute("CREATE TABLE IF NOT EXISTS tags (id INTEGER PRIMARY KEY, name TEXT UNIQUE);")
    
    # 4. Таблица products (category_id вместо текста)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY, title TEXT, description TEXT, category_id INTEGER, price REAL, 
        discountPercentage REAL, rating REAL, stock INTEGER, brand TEXT, sku TEXT, 
        weight INTEGER, warrantyInformation TEXT, shippingInformation TEXT, availabilityStatus TEXT, 
        returnPolicy TEXT, minimumOrderQuantity INTEGER, meta TEXT, images TEXT, thumbnail TEXT,
        FOREIGN KEY (category_id) REFERENCES categories(id)
    );
    """)
    
    # 5. Связь M:N для продуктов
    conn.execute("""CREATE TABLE IF NOT EXISTS product_tags (product_id INTEGER, tag_id INTEGER, PRIMARY KEY (product_id, tag_id), FOREIGN KEY (product_id) REFERENCES products(id), FOREIGN KEY (tag_id) REFERENCES tags(id));""")
    
    # 6. Таблица posts
    conn.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY, title TEXT, body TEXT, userId INTEGER, views INTEGER, 
        FOREIGN KEY (userId) REFERENCES users(id)
    );
    """)
    
    # 7. Связь M:N для постов
    conn.execute("""CREATE TABLE IF NOT EXISTS post_tags (post_id INTEGER, tag_id INTEGER, PRIMARY KEY (post_id, tag_id), FOREIGN KEY (post_id) REFERENCES posts(id), FOREIGN KEY (tag_id) REFERENCES tags(id));""")
    
    # 8. Таблица comments
    conn.execute("""
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY, body TEXT, postId INTEGER, likes INTEGER, userId INTEGER, 
        FOREIGN KEY (postId) REFERENCES posts(id), FOREIGN KEY (userId) REFERENCES users(id)
    );
    """)
    
    # 9. Корзины и их содержимое
    conn.execute("""CREATE TABLE IF NOT EXISTS carts (id INTEGER PRIMARY KEY, userId INTEGER, total REAL, discountedTotal REAL, totalProducts INTEGER, totalQuantity INTEGER, FOREIGN KEY (userId) REFERENCES users(id));""")
    conn.execute("""CREATE TABLE IF NOT EXISTS cart_items (id INTEGER PRIMARY KEY, cart_id INTEGER, product_id INTEGER, title TEXT, price REAL, quantity INTEGER, total REAL, discountPercentage REAL, discountedTotal REAL, thumbnail TEXT, FOREIGN KEY (cart_id) REFERENCES carts(id), FOREIGN KEY (product_id) REFERENCES products(id));""")
    
    # 10. Задачи (Todos)
    conn.execute("""CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY, todo TEXT, completed BOOLEAN, userId INTEGER, FOREIGN KEY (userId) REFERENCES users(id));""")
    
    conn.commit()
    print("Схема БД успешно создана (с нормализацией)!")

if __name__ == "__main__":
    if os.path.exists("dummyjson.db"):
        os.remove("dummyjson.db")
    connection = sqlite3.connect("dummyjson.db")
    init_db(connection)
    connection.close()