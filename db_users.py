import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS app_users 
                 (id INTEGER PRIMARY KEY, login TEXT UNIQUE, password_hash TEXT, role TEXT)''')
                 
    # Сразу создадим одного Владельца, чтобы тебе было с кого начать
    try:
        hashed_owner = generate_password_hash("owner123")
        c.execute("INSERT INTO app_users (login, password_hash, role) VALUES (?, ?, ?)", 
                  ("owner", hashed_owner, "owner"))
    except sqlite3.IntegrityError:
        pass
        
    conn.commit()
    conn.close()

def add_user(login, password, role='user'):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        hashed = generate_password_hash(password)
        c.execute("INSERT INTO app_users (login, password_hash, role) VALUES (?, ?, ?)", (login, hashed, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def check_user(login, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT password_hash, role FROM app_users WHERE login = ?", (login,))
    row = c.fetchone()
    conn.close()
    
    if row and check_password_hash(row[0], password):
        return row[1] 
    return None

def get_all_users():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT login, role FROM app_users")
    users = c.fetchall()
    conn.close()
    return users

init_db()