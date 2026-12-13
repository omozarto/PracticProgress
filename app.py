import config
import db_users
from flask import Flask, request, session, redirect, render_template

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

@app.route("/")
def glav():
    return render_template("main.html")

@app.route("/aut", methods=["GET", "POST"])
def aut():
    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password")
        
        # Проверка Админа из config.py
        if login == config.ADMIN_LOGIN and password == config.ADMIN_PASSWORD:
            session["user"] = login
            session["role"] = "admin"
            return redirect("/")
            
        # Проверка Владельца или Пользователя из SQLite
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
    return render_template("users.html", users=all_users)

@app.route("/exit")
def exit_app():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)