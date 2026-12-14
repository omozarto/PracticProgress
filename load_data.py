import sqlite3
import json
from db import init_db

def load_all():
    conn = sqlite3.connect("dummyjson.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    init_db(conn)
    cursor = conn.cursor()

    print("Начинаем загрузку...")

    # --- 1. USERS и их вложенные таблицы ---
    with open("fixtures/users.json", "r", encoding="utf-8") as f:
        users = json.load(f)["users"]
        for u in users:
            cursor.execute("""
                INSERT OR IGNORE INTO users (id, firstName, lastName, maidenName, age, gender, email, phone, username, birthDate, image, bloodGroup, height, weight, eyeColor, ip, macAddress, university, ein, ssn, userAgent, role)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (u["id"], u.get("firstName"), u.get("lastName"), u.get("maidenName"), u.get("age"), u.get("gender"), u.get("email"), u.get("phone"), u.get("username"), u.get("birthDate"), u.get("image"), u.get("bloodGroup"), u.get("height"), u.get("weight"), u.get("eyeColor"), u.get("ip"), u.get("macAddress"), u.get("university"), u.get("ein"), u.get("ssn"), u.get("userAgent"), u.get("role")))
            
            # Адрес
            if "address" in u:
                a = u["address"]
                coords = a.get("coordinates", {})
                cursor.execute("INSERT OR IGNORE INTO user_addresses (user_id, address, city, state, country, postalCode, lat, lng) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                               (u["id"], a.get("address"), a.get("city"), a.get("state"), a.get("country"), a.get("postalCode"), coords.get("lat"), coords.get("lng")))
            # Банк
            if "bank" in u:
                b = u["bank"]
                cursor.execute("INSERT OR IGNORE INTO user_banks (user_id, cardExpire, cardNumber, cardType, currency, iban) VALUES (?, ?, ?, ?, ?, ?)",
                               (u["id"], b.get("cardExpire"), b.get("cardNumber"), b.get("cardType"), b.get("currency"), b.get("iban")))
            # Компания
            if "company" in u:
                c = u["company"]
                ca = c.get("address", {})
                cursor.execute("INSERT OR IGNORE INTO user_companies (user_id, name, department, title, address, city, state, country, postalCode) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                               (u["id"], c.get("name"), c.get("department"), c.get("title"), ca.get("address"), ca.get("city"), ca.get("state"), ca.get("country"), ca.get("postalCode")))
            # Волосы
            if "hair" in u:
                cursor.execute("INSERT OR IGNORE INTO user_hair (user_id, color, type) VALUES (?, ?, ?)", (u["id"], u["hair"].get("color"), u["hair"].get("type")))
    print("Users загружены.")

    # --- 2. CATEGORIES, TAGS, PRODUCTS ---
    with open("fixtures/products.json", "r", encoding="utf-8") as f:
        products = json.load(f)["products"]
        for p in products:
            # Категория
            cat_name = p.get("category", "unknown")
            cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (cat_name,))
            cursor.execute("SELECT id FROM categories WHERE name = ?", (cat_name,))
            cat_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT OR IGNORE INTO products (id, title, description, category_id, price, discountPercentage, rating, stock, brand, sku, weight, warrantyInformation, shippingInformation, availabilityStatus, returnPolicy, minimumOrderQuantity, meta, images, thumbnail)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (p["id"], p.get("title"), p.get("description"), cat_id, p.get("price"), p.get("discountPercentage"), p.get("rating"), p.get("stock"), p.get("brand"), p.get("sku"), p.get("weight"), p.get("warrantyInformation"), p.get("shippingInformation"), p.get("availabilityStatus"), p.get("returnPolicy"), p.get("minimumOrderQuantity"), json.dumps(p.get("meta", {})), json.dumps(p.get("images", [])), p.get("thumbnail")))
            
            # Теги (M:N)
            for tag in p.get("tags", []):
                cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
                cursor.execute("SELECT id FROM tags WHERE name = ?", (tag,))
                tag_id = cursor.fetchone()[0]
                cursor.execute("INSERT OR IGNORE INTO product_tags (product_id, tag_id) VALUES (?, ?)", (p["id"], tag_id))
    print("Products, Categories и Tags загружены.")

    # --- 3. POSTS, TAGS, COMMENTS ---
    with open("fixtures/posts.json", "r", encoding="utf-8") as f:
        posts = json.load(f)["posts"]
        for p in posts:
            cursor.execute("INSERT OR IGNORE INTO posts (id, title, body, userId, views) VALUES (?, ?, ?, ?, ?)", (p["id"], p.get("title"), p.get("body"), p.get("userId"), p.get("views")))
            for tag in p.get("tags", []):
                cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
                cursor.execute("SELECT id FROM tags WHERE name = ?", (tag,))
                tag_id = cursor.fetchone()[0]
                cursor.execute("INSERT OR IGNORE INTO post_tags (post_id, tag_id) VALUES (?, ?)", (p["id"], tag_id))
    print("Posts и Post_Tags загружены.")

    with open("fixtures/comments.json", "r", encoding="utf-8") as f:
        comments = json.load(f)["comments"]
        for c in comments:
            u = c.get("user", {})
            cursor.execute("INSERT OR IGNORE INTO comments (id, body, postId, likes, userId) VALUES (?, ?, ?, ?, ?)", (c["id"], c.get("body"), c.get("postId"), c.get("likes"), u.get("id")))
    print("Comments загружены.")

    # --- 4. CARTS ---
    with open("fixtures/carts.json", "r", encoding="utf-8") as f:
        carts = json.load(f)["carts"]
        for c in carts:
            cursor.execute("INSERT OR IGNORE INTO carts (id, userId, total, discountedTotal, totalProducts, totalQuantity) VALUES (?, ?, ?, ?, ?, ?)", (c["id"], c.get("userId"), c.get("total"), c.get("discountedTotal"), c.get("totalProducts"), c.get("totalQuantity")))
            for item in c.get("products", []):
                cursor.execute("INSERT OR IGNORE INTO cart_items (id, cart_id, product_id, title, price, quantity, total, discountPercentage, discountedTotal, thumbnail) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                               (item.get("id"), c["id"], item.get("id"), item.get("title"), item.get("price"), item.get("quantity"), item.get("total"), item.get("discountPercentage"), item.get("discountedTotal"), item.get("thumbnail")))
    print("Carts и Cart_Items загружены.")

    # --- 5. TODOS ---
    with open("fixtures/todos.json", "r", encoding="utf-8") as f:
        todos = json.load(f)["todos"]
        for t in todos:
            cursor.execute("INSERT OR IGNORE INTO todos (id, todo, completed, userId) VALUES (?, ?, ?, ?)", (t["id"], t.get("todo"), t.get("completed"), t.get("userId")))
    print("Todos загружены.")

    conn.commit()
    conn.close()
    print("Загрузка завершена!")

if __name__ == "__main__":
    load_all()