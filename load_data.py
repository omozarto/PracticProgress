import sqlite3
import json
from db import init_db

def insert_users(conn, users):
    sql = """
    INSERT OR IGNORE INTO users (id, firstName, lastName, maidenName, age, gender, email, phone, username, birthDate, image, bloodGroup, height, weight, eyeColor, hair, ip, address, macAddress, university, bank, company, ein, ssn, userAgent, crypto, role)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    data = []
    for u in users:
        data.append((u.get("id"), u.get("firstName"), u.get("lastName"), u.get("maidenName"), u.get("age"), u.get("gender"), u.get("email"), u.get("phone"), u.get("username"), u.get("birthDate"), u.get("image"), u.get("bloodGroup"), u.get("height"), u.get("weight"), u.get("eyeColor"), json.dumps(u.get("hair", {})), u.get("ip"), json.dumps(u.get("address", {})), u.get("macAddress"), u.get("university"), json.dumps(u.get("bank", {})), json.dumps(u.get("company", {})), u.get("ein"), u.get("ssn"), u.get("userAgent"), json.dumps(u.get("crypto", {})), u.get("role")))
    conn.executemany(sql, data)
    print(f"Загружено пользователей: {len(data)}")

def insert_products(conn, products):
    sql = """
    INSERT OR IGNORE INTO products (id, title, description, category, price, discountPercentage, rating, stock, tags, brand, sku, weight, dimensions, warrantyInformation, shippingInformation, availabilityStatus, reviews, returnPolicy, minimumOrderQuantity, meta, images, thumbnail)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    data = []
    for p in products:
        data.append((p.get("id"), p.get("title"), p.get("description"), p.get("category"), p.get("price"), p.get("discountPercentage"), p.get("rating"), p.get("stock"), json.dumps(p.get("tags", [])), p.get("brand"), p.get("sku"), p.get("weight"), json.dumps(p.get("dimensions", {})), p.get("warrantyInformation"), p.get("shippingInformation"), p.get("availabilityStatus"), json.dumps(p.get("reviews", [])), p.get("returnPolicy"), p.get("minimumOrderQuantity"), json.dumps(p.get("meta", {})), json.dumps(p.get("images", [])), p.get("thumbnail")))
    conn.executemany(sql, data)
    print(f"Загружено продуктов: {len(data)}")

def insert_posts(conn, posts):
    sql = """
    INSERT OR IGNORE INTO posts (id, title, body, userId, tags, reactions, views)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    data = []
    for p in posts:
        data.append((p.get("id"), p.get("title"), p.get("body"), p.get("userId"), json.dumps(p.get("tags", [])), json.dumps(p.get("reactions", {})), p.get("views")))
    conn.executemany(sql, data)
    print(f"Загружено постов: {len(data)}")

def insert_comments(conn, comments):
    sql = """
    INSERT OR IGNORE INTO comments (id, body, postId, likes, userId, username, fullName)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    data = []
    for c in comments:
        u = c.get("user", {})
        data.append((c.get("id"), c.get("body"), c.get("postId"), c.get("likes"), u.get("id"), u.get("username"), u.get("fullName")))
    conn.executemany(sql, data)
    print(f"Загружено комментариев: {len(data)}")

if __name__ == "__main__":
    conn = sqlite3.connect("dummyjson.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    init_db(conn)
    
    print("Начинаем загрузку...")
    with open("fixtures/users.json", "r", encoding="utf-8") as f: insert_users(conn, json.load(f)["users"])
    with open("fixtures/products.json", "r", encoding="utf-8") as f: insert_products(conn, json.load(f)["products"])
    with open("fixtures/posts.json", "r", encoding="utf-8") as f: insert_posts(conn, json.load(f)["posts"])
    with open("fixtures/comments.json", "r", encoding="utf-8") as f: insert_comments(conn, json.load(f)["comments"])
    
    conn.commit()
    conn.close()
    print("Загрузка завершена!")