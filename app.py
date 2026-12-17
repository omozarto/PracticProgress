import config
import db_users
import sqlite3
import requests
from flask import Flask, request, session, redirect, render_template, Response

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# ===== ВСПОМОГАТЕЛЬНЫЕ =====
def db_conn():
    conn = sqlite3.connect("dummyjson.db")
    conn.row_factory = sqlite3.Row
    return conn

# ===== ГЛАВНАЯ =====
@app.route("/")
def glav():
    return render_template("main.html", active_page='home')

@app.route("/about")
def about():
    return render_template("about.html", active_page='about')

# ===== АВТОРИЗАЦИЯ =====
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

# ===== ПОЛЬЗОВАТЕЛИ =====
@app.route("/users")
def users_list():
    if not session.get("user"):
        return redirect("/aut")
    all_users = db_users.get_all_users()
    return render_template("users.html", users=all_users, active_page='users')

# ===== ТОВАРЫ (ФИЛЬТРЫ + СТОЛБЦЫ + КАРТОЧКА) =====
@app.route("/products")
def products_list():
    if not session.get("user"):
        return redirect("/aut")

    page = request.args.get("page", 1, type=int)
    sort = request.args.get("sort", "id")
    category = request.args.get("category", "")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)

    # выбор столбцов
    default_cols = ["id", "title", "category", "price", "rating", "stock", "brand"]
    cols = request.args.getlist("cols")
    if not cols:
        cols = default_cols

    per_page = 10
    offset = (page - 1) * per_page

    allowed_sorts = {"id": "products.id", "price": "products.price", "rating": "products.rating"}
    sort_col = allowed_sorts.get(sort, "products.id")

    conn = db_conn()
    cur = conn.cursor()

    # категории для фильтра
    cur.execute("SELECT id, name FROM categories ORDER BY name")
    categories = cur.fetchall()

    # условия WHERE
    where = []
    params = []
    if category:
        where.append("categories.name = ?")
        params.append(category)
    if min_price is not None:
        where.append("products.price >= ?")
        params.append(min_price)
    if max_price is not None:
        where.append("products.price <= ?")
        params.append(max_price)
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""

    # общее количество с учётом фильтров
    cur.execute(f"""
        SELECT COUNT(*)
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
        {where_sql}
    """, params)
    total = cur.fetchone()[0]

    # выборка
    cur.execute(f"""
        SELECT products.id, products.title, categories.name AS category,
               products.price, products.rating, products.stock, products.brand
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
        {where_sql}
        ORDER BY {sort_col}
        LIMIT ? OFFSET ?
    """, params + [per_page, offset])
    products = cur.fetchall()
    conn.close()

    pages = (total + per_page - 1) // per_page

    return render_template(
        "products.html",
        products=products,
        page=page,
        pages=pages,
        sort=sort,
        category=category,
        min_price=min_price,
        max_price=max_price,
        categories=categories,
        cols=cols,
        active_page='products'
    )

@app.route("/product/<int:product_id>")
def product_card(product_id):
    if not session.get("user"):
        return redirect("/aut")
    conn = db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT products.id, products.title, categories.name AS category,
               products.price, products.rating, products.stock, products.brand,
               products.description
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
        WHERE products.id = ?
    """, (product_id,))
    product = cur.fetchone()
    # теги товара (M:N)
    cur.execute("""
        SELECT tags.name FROM product_tags
        JOIN tags ON product_tags.tag_id = tags.id
        WHERE product_tags.product_id = ?
    """, (product_id,))
    tags = [r["name"] for r in cur.fetchall()]
    conn.close()
    if not product:
        return "Товар не найден", 404
    return render_template("product_card.html", product=product, tags=tags, active_page='products')

# ===== КОРЗИНЫ =====
@app.route("/carts")
def carts_list():
    if not session.get("user"):
        return redirect("/aut")
    conn = db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.id, u.firstName, u.lastName, p.title, ci.quantity, p.price, ci.total
        FROM cart_items ci
        JOIN carts c ON ci.cart_id = c.id
        JOIN users u ON c.userId = u.id
        JOIN products p ON ci.product_id = p.id
        LIMIT 30
    """)
    items = cur.fetchall()
    conn.close()
    return render_template("carts.html", items=items, active_page='carts')

# ===== ПОСТЫ =====
@app.route("/posts")
def posts_list():
    if not session.get("user"):
        return redirect("/aut")
    conn = db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT posts.id, posts.title, users.firstName, users.lastName, posts.views
        FROM posts
        JOIN users ON posts.userId = users.id
        LIMIT 30
    """)
    posts = cur.fetchall()
    conn.close()
    return render_template("posts.html", posts=posts, active_page='posts')

# ===== СРАВНЕНИЕ API vs БД =====
@app.route("/compare")
def compare():
    if not session.get("user"):
        return redirect("/aut")

    # данные из API
    try:
        r = requests.get("https://dummyjson.com/products?limit=5", timeout=10)
        api_products = r.json().get("products", [])
    except Exception as e:
        api_products = []
        api_error = str(e)

    # данные из БД
    conn = db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT products.id, products.title, categories.name AS category,
               products.price, products.rating, products.stock, products.brand
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
        ORDER BY products.id
        LIMIT 5
    """)
    db_products = cur.fetchall()
    conn.close()

    return render_template("compare.html", api_products=api_products, db_products=db_products, active_page='compare')

# ===== ЭКСПОРТ CSV =====
@app.route("/export/products")
def export_products():
    if not session.get("user"):
        return redirect("/aut")
    conn = db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT products.id, products.title, categories.name, products.price, products.rating, products.stock, products.brand
        FROM products
        LEFT JOIN categories ON products.category_id = categories.id
    """)
    rows = cur.fetchall()
    conn.close()

    lines = ["ID,Название,Категория,Цена,Рейтинг,Остаток,Бренд"]
    for r in rows:
        lines.append(",".join(["" if x is None else str(x).replace(",", " ") for x in r]))
    csv_data = "\n".join(lines)

    return Response(csv_data, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=products.csv"})

# ===== ВЫХОД =====
@app.route("/exit")
def exit_app():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)