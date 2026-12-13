import sqlite3
import os

def init_db(conn):
    conn.execute("PRAGMA foreign_keys = ON;")
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT, maidenName TEXT, age INTEGER, 
        gender TEXT, email TEXT UNIQUE, phone TEXT, username TEXT UNIQUE, birthDate TEXT, 
        image TEXT, bloodGroup TEXT, height INTEGER, weight REAL, eyeColor TEXT, hair TEXT, 
        ip TEXT, address TEXT, macAddress TEXT, university TEXT, bank TEXT, company TEXT, 
        ein TEXT, ssn TEXT, userAgent TEXT, crypto TEXT, role TEXT
    );
    """)
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY, title TEXT, description TEXT, category TEXT, price REAL, 
        discountPercentage REAL, rating REAL, stock INTEGER, tags TEXT, brand TEXT, sku TEXT, 
        weight INTEGER, dimensions TEXT, warrantyInformation TEXT, shippingInformation TEXT, 
        availabilityStatus TEXT, reviews TEXT, returnPolicy TEXT, minimumOrderQuantity INTEGER, 
        meta TEXT, images TEXT, thumbnail TEXT
    );
    """)
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY, title TEXT, body TEXT, userId INTEGER, tags TEXT, 
        reactions TEXT, views INTEGER, FOREIGN KEY (userId) REFERENCES users(id)
    );
    """)
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY, body TEXT, postId INTEGER, likes INTEGER, userId INTEGER, 
        username TEXT, fullName TEXT, 
        FOREIGN KEY (postId) REFERENCES posts(id), FOREIGN KEY (userId) REFERENCES users(id)
    );
    """)
    conn.commit()
    print("Схема БД успешно создана!")

if __name__ == "__main__":
    if os.path.exists("dummyjson.db"):
        os.remove("dummyjson.db")
    
    connection = sqlite3.connect("dummyjson.db")
    init_db(connection)
    connection.close()