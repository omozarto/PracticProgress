import config
import db_users
import sqlite3
from flask import Flask, request, session, redirect, render_template, Response

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

@app.route("/")
def glav():
    return render_template("main.html", active_page='home')

@app.route("/aut", methods=["GET", "POST"])
def aut():
    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password")
        
        if login == config.ADMIN_LOGIN and password == config.ADMIN_PASSWORD:
            session["user"] = login
            session["role"] = "admin"
            return redirect("/")
            
        role = db_users.check_user(login, password)
        if role:
            session["user"] = login
            session["role"] = role
            return redirect("/")
            
        return render_template("login.html", error="Неверный логин или пароль")

    return render_template("login.html")

@app.route("/reg", methods=["GET", "POST"])
def reg():
    if session.get("role") not in ["admin", "owner"]:
        return "У вас нет прав. <a href='/'>На главную</a>"

    if request.method == "POST":
        new_login = request.form.get("new_login")
        new_password = request.form.get("new_password")
        
        if new_login == config.ADMIN_LOGIN:
            return render_template("register.html", error="Этот логин зарезервирован")

        if db_users.add_user(new_login, new_password, 'user'):
            return render_template("register.html", success=f"Пользователь {new_login} успешно создан!")
        else:
            return render_template("register.html", error="Такой логин уже существует")

    return render_template("register.html")

@app.route("/users")
def users_list():
    if not session.get("user"):
        return redirect("/aut")
    all_users = db_users.get_all_users()
    return render_template("users.html", users=all_users, active_page='users')

@app.route("/products")
def products_list():
    if not session.get("user"):
        return redirect("/aut")
    page = request.args.get("page", 1, type=int)
    sort = request.args.get("sort", "id")
    per_page = 10
    offset = (page - 1) * per_page

    allowed_sorts = {"id": "products.id", "price": "products.price", "rating": "products.rating"}
    sort_col = allowed_sorts.get(sort, "products.id")

    conn = sqlite3.connect("dummyjson.db")
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM products")
    total = cursor.fetchone()[0]
    cursor.execute(f"""
        SELECT products.id, products.title, categories.name, products.price, products.rating, products.stock, products.brand
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
        ORDER BY {sort_col}
        LIMIT ? OFFSET ?
    """, (per_page, offset))
    products = cursor.fetchall()
    conn.close()

    pages = (total + per_page - 1) // per_page
    return render_template("products.html", products=products, page=page, pages=pages, sort=sort, active_page='products')

@app.route("/carts")
def carts_list():
    if not session.get("user"):
        return redirect("/aut")
    conn = sqlite3.connect("dummyjson.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, u.firstName, u.lastName, p.title, ci.quantity, p.price, ci.total
        FROM cart_items ci
        JOIN carts c ON ci.cart_id = c.id
        JOIN users u ON c.userId = u.id
        JOIN products p ON ci.product_id = p.id
        LIMIT 30
    """)
    items = cursor.fetchall()
    conn.close()
    return render_template("carts.html", items=items, active_page='carts')

@app.route("/posts")
def posts_list():
    if not session.get("user"):
        return redirect("/aut")
    conn = sqlite3.connect("dummyjson.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT posts.id, posts.title, users.firstName, users.lastName, posts.views
        FROM posts
        JOIN users ON posts.userId = users.id
        LIMIT 30
    """)
    posts = cursor.fetchall()
    conn.close()
    return render_template("posts.html", posts=posts, active_page='posts')

@app.route("/export/products")
def export_products():
    if not session.get("user"):
        return redirect("/aut")
    conn = sqlite3.connect("dummyjson.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT products.id, products.title, categories.name, products.price, products.rating, products.stock, products.brand
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
    """)
    rows = cursor.fetchall()
    conn.close()

    lines = ["ID,Название,Категория,Цена,Рейтинг,Остаток,Бренд"]
    for r in rows:
        lines.append(",".join(["" if x is None else str(x).replace(",", " ") for x in r]))
    csv_data = "\n".join(lines)

    return Response(csv_data, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=products.csv"})

@app.route("/exit")
def exit_app():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)