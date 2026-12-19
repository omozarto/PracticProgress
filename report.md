# Отчёт по практической работе

**Тема:** Выгрузка данных из внешнего API (DummyJSON), загрузка в СУБД SQLite и отображение в web-приложении.

**Проект:** Веб-приложение «Прогресс Агро».

**Состав команды и распределение ролей:**

| Участник | Роль |
|---|---|
| Прохорович Дарья | Руководитель команды, веб-разработка (фронтенд + бэкенд), настройка сервера, деплой |
| Куксенко Никодим | Проектирование и загрузка базы данных SQLite |
| Сергей (neefr1k) | Разработка модуля работы с API и выгрузки CSV |

---

## Этап 1–2. Подготовка сервера и подключение по SSH

Выполнено:
- Подключение к серверу Ubuntu по SSH с использованием ключа `server2.key`.
- Установка окружения: `python3`, `python3-venv`, `pip`, `git`.
- Создание папки проекта, развёртывание виртуального окружения (`venv`).
- Установка зависимостей (`requests`, `pandas`, `flask`) и формирование `requirements.txt`.
- Настройка запуска приложения за NGINX с префиксом `/service` (`ProxyFix`, `PREFIX = "/service"`, `host="0.0.0.0"`, `debug=False`).
- Настройка SSH-туннеля для доступа к веб-приложению (`ssh -L 10100:localhost:5000 user@IP`).
- Добавление `server2.key`, `*.key`, `*.pem`, `.vscode/` в `.gitignore`.

---

## Этап 3. Ознакомление с сервисом DummyJSON и изучение документации

Изучена документация: https://dummyjson.com/docs и спецификация OpenAPI: https://dummyjson.com/openapi.json.

Ресурсы: users, products, carts, posts, comments, todos, recipes, quotes.

Схемы взаимосвязей:
- `carts.userId` → `users.id`;
- `cart_items.productId` → `products.id`;
- `posts.userId` → `users.id`;
- `comments.postId` → `posts.id`;
- `comments.userId` → `users.id`;
- `todos.userId` → `users.id`.

Особенность сервиса: POST/PUT/DELETE имитируются — сервер возвращает новый id, но данные не сохраняются. Поэтому хранение данных реализовано в собственной СУБД SQLite.

---

## Этап 4. Тестирование API в Bruno

Коллекция: `dummyjson-practice`, окружение `Local` (`baseUrl = https://dummyjson.com`).

### Обязательные запросы

| № | Метод | URL | Статус | Content-Type |
|---|---|---|---|---|
| 1 | GET | `/products?limit=10&skip=0` | 200 OK | application/json |
| 2 | GET | `/users/1` | 200 OK | application/json |
| 3 | GET | `/users/1/posts` | 200 OK | application/json |
| 4 | GET | `/posts/1/comments` | 200 OK | application/json |
| 5 | GET | `/carts/user/1` | 200 OK | application/json |
| 6 | POST | `/auth/login` | 200 OK | application/json |

Запрос 6 (POST): тело `{"username": "emilys", "password": "emilyspass"}`. Ответ: `accessToken`, `refreshToken`, данные пользователя.

Структура ответов: список товаров — массив `products`, поля `total`, `skip`, `limit`; пользователь — объект с полями `id`, `firstName`, `lastName`, `email`, `address`, `bank`, `company` и др.; посты — массив `posts`; комментарии — массив `comments`; корзины — массив `carts`.

### Запросы с ошибками

| № | Метод | URL | Статус | Ответ |
|---|---|---|---|---|
| 7 | GET | `/products/99999` | 404 Not Found | `{"message": "Product with id '99999' not found"}` |
| 8 | GET | `/products?limit=-1` | 400 Bad Request | `{"message": "Invalid 'limit' - should be a positive number"}` |
| 9 | GET | `/nonexistent` | 404 Not Found | HTML-ответ |

Скриншоты: `screenshots/bruno/01_products_list.png` … `09_error_nonexistent.png`.

---

## Этап 5. Реализация запросов в Python и выгрузка в CSV

### Текст `api_client.py`

```python
import time
import requests

BASE_URL = "https://dummyjson.com"


def _request_with_retries(
    method: str,
    url: str,
    params: dict | None = None,
    json_data: dict | None = None,
    max_retries: int = 3,
    timeout: int = 60,
) -> dict:
    """Выполняет HTTP-запрос с обработкой ошибок 4xx/5xx, повторами и паузами."""
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                timeout=timeout,
            )

            if 400 <= response.status_code < 500:
                print(f"[Ошибка {response.status_code}] Клиентская ошибка для {url}: {response.text}")
                response.raise_for_status()

            if response.status_code >= 500:
                print(f"[Ошибка {response.status_code}] Серверная ошибка (попытка {attempt}/{max_retries})")
                if attempt == max_retries:
                    response.raise_for_status()
                time.sleep(attempt)
                continue

            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"[Сбой запроса] {e} (попытка {attempt}/{max_retries})")
            if attempt == max_retries:
                raise
            time.sleep(attempt)

    return {}


def get_products(limit: int = 0, skip: int = 0) -> list[dict]:
    start_time = time.perf_counter()
    url = f"{BASE_URL}/products"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("products", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'products' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def get_users(limit: int = 0, skip: int = 0) -> list[dict]:
    start_time = time.perf_counter()
    url = f"{BASE_URL}/users"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("users", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'users' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def get_posts(limit: int = 0, skip: int = 0) -> list[dict]:
    start_time = time.perf_counter()
    url = f"{BASE_URL}/posts"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("posts", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'posts' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def login(username: str, password: str) -> dict:
    url = f"{BASE_URL}/auth/login"
    payload = {"username": username, "password": password}
    return _request_with_retries("POST", url, json_data=payload)


def get_user_carts(user_id: int) -> list[dict]:
    url = f"{BASE_URL}/users/{user_id}/carts"
    data = _request_with_retries("GET", url)
    return data.get("carts", [])


def get_user_posts(user_id: int) -> list[dict]:
    url = f"{BASE_URL}/users/{user_id}/posts"
    data = _request_with_retries("GET", url)
    return data.get("posts", [])


def get_post_comments(post_id: int) -> list[dict]:
    url = f"{BASE_URL}/posts/{post_id}/comments"
    data = _request_with_retries("GET", url)
    return data.get("comments", [])
```

Реализовано:
- обработка ошибок 4xx/5xx, повторные попытки с паузой (`_request_with_retries`);
- поддержка `limit=0` (полная выгрузка) и `skip` (пагинация);
- замер времени выполнения запросов (`time.perf_counter()`).

### Выгрузка в CSV (`export_csv.py`)

Проверка выгрузки через Pandas:

| Файл | shape |
|---|---|
| `products.csv` | (194, 22) |
| `users.csv` | (208, 28) |
| `posts.csv` | (251, 7) |

Скриншот вывода `shape` и `head()`: `screenshots/10_export_csv.png`.

*Примечание:* при повторном запуске `export_csv.py` DummyJSON не отдавал полный объём данных (Read timed out на `limit=0`). Код `api_client.py` корректно обрабатывает сетевые ошибки (3 попытки с паузой). Для сверки использованы CSV-файлы, выгруженные ранее.

---

## Этап 6. База данных SQLite

Файлы: `db.py`, `load_data.py`, `check_db.py`, `fixtures/*.json`.

### Схема БД (таблицы и ключи)

| Таблица | Первичный ключ | Внешние ключи |
|---|---|---|
| users | id | — |
| user_addresses | user_id | user_id → users.id |
| user_banks | user_id | user_id → users.id |
| user_companies | user_id | user_id → users.id |
| user_hair | user_id | user_id → users.id |
| categories | id | — |
| tags | id | — |
| products | id | category_id → categories.id |
| product_tags | (product_id, tag_id) | product_id → products.id, tag_id → tags.id |
| posts | id | userId → users.id |
| post_tags | (post_id, tag_id) | post_id → posts.id, tag_id → tags.id |
| comments | id | postId → posts.id, userId → users.id |
| carts | id | userId → users.id |
| cart_items | id | cart_id → carts.id, product_id → products.id |
| todos | id | userId → users.id |

Связи:
- 1:1 — `users` ↔ `user_addresses`, `user_banks`, `user_companies`, `user_hair`;
- 1:M — `categories` → `products`, `users` → `posts`, `posts` → `comments`, `carts` → `cart_items`;
- M:N — `products` ↔ `tags` через `product_tags`, `posts` ↔ `tags` через `post_tags`.

### Загрузка данных (`load_data.py`)

- Загрузка из `fixtures/*.json` в порядке зависимостей.
- Использование `INSERT OR IGNORE` для исключения дублирования.

### Контрольные запросы (`check_db.py`) и результаты

Количество записей по таблицам:

| Таблица | Записей |
|---|---|
| users | 208 |
| products | 194 |
| posts | 251 |
| comments | 340 |
| categories | 24 |
| tags | 306 |
| carts | 208 |
| todos | 254 |

Проверка целостности (LEFT JOIN):
```sql
SELECT COUNT(*) FROM posts 
LEFT JOIN users ON posts.userId = users.id 
WHERE users.id IS NULL;
```
Результат: **0** (битых ссылок нет).

```sql
SELECT COUNT(*) FROM products 
LEFT JOIN categories ON products.category_id = categories.id 
WHERE categories.id IS NULL;
```
Результат: **0**.

Выборка с JOIN (посты с именами авторов):
```sql
SELECT posts.id, posts.title, users.firstName, users.lastName 
FROM posts 
JOIN users ON posts.userId = users.id 
LIMIT 5;
```
Результат: например `ID: 1 | His mother had always taught h... | Автор: Ava Harris` и т.д.

Выборка M:N (продукты и теги):
```sql
SELECT products.title, tags.name 
FROM products 
JOIN product_tags ON products.id = product_tags.product_id 
JOIN tags ON product_tags.tag_id = tags.id 
LIMIT 5;
```
Результат: например `Essence Mascara Lash... | beauty`, `Essence Mascara Lash... | mascara` и т.д.

Скриншот вывода `check_db.py`: `screenshots/11_check_db.png`.

---

## Этап 7. Веб-приложение (Flask)

Файлы: `app.py`, `config.py`, `db_users.py`, `templates/*.html`, `static/style.css`.

### Авторизация и роли

- Страница входа, хеширование паролей (`generate_password_hash`, `check_password_hash`).
- Системный администратор задан в `config.py` (не в БД).
- Роли: администратор, владелец, пользователь.
- Регистрация новых пользователей доступна администратору и владельцу.
- Управление сессией, защита маршрутов (`if not session.get("user")`).

### Страницы и функционал

- Главная страница (`/`).
- Страница «О компании» (`/about`).
- Список пользователей (`/users`).
- Каталог товаров (`/products`): фильтры по категории и цене, сортировка (ID, цена, рейтинг), пагинация, выбор отображаемых столбцов.
- Карточка товара (`/product/<id>`) с тегами (M:N).
- Корзины (`/carts`) с JOIN `cart_items → products`.
- Посты (`/posts`) с JOIN `posts → users`.
- Сравнение данных API и БД (`/compare`).
- Экспорт CSV (`/export/products`).
- Выход (`/exit`).

### Шаблоны Jinja2

`base.html`, `main.html`, `login.html`, `register.html`, `users.html`, `products.html`, `product_card.html`, `carts.html`, `posts.html`, `about.html`, `compare.html`.

### Стили

`static/style.css` — единое оформление в стиле «Прогресс Агро».

### Демонстрация web-приложения

- `screenshots/site/12_home.jpeg` — главная страница.
- `screenshots/site/13_login.jpeg` — страница входа.
- `screenshots/site/14_products.jpeg` — каталог товаров.
- `screenshots/site/14_products_filters.jpeg` — каталог товаров с фильтрами, сортировкой и пагинацией.
- `screenshots/site/15_carts.jpeg` — корзины (выборка с JOIN `cart_items → products`).
- `screenshots/site/16_posts.jpeg` — посты с авторами (JOIN `posts → users`).
- `screenshots/site/17_compare.jpeg` — сравнение данных API и БД.
- `screenshots/site/18_product_card.jpeg` — карточка товара с тегами.
- `screenshots/site/19_about.jpeg` — страница «О компании».
- `screenshots/site/20_users.jpeg` — список пользователей приложения.

---

## Контрольные вопросы

**1. Почему сервис не сохраняет данные при POST?**
DummyJSON — тестовый (mock) API. Операции POST, PUT, DELETE имитируются: сервер возвращает ответ с новым идентификатором, но фактически данные не сохраняются. Поэтому постоянное хранение реализовано в собственной СУБД SQLite.

**2. Как обеспечена целостность ссылок?**
- В схеме БД заданы внешние ключи (`FOREIGN KEY`) и включён режим `PRAGMA foreign_keys = ON`.
- При загрузке соблюдался порядок зависимостей (сначала `users`, `categories`, затем `products`, `carts`, `posts`, `comments`, `todos`).
- Выполнены контрольные запросы с `LEFT JOIN ... WHERE ... IS NULL` — проверено, что битых ссылок нет (0).

**3. Чем нормализованное хранение в БД отличается от структуры ответа API?**
В ответе API данные представлены в виде вложенных JSON-объектов и массивов (например, `address`, `bank`, `company`, `reviews`, `tags`). В нормализованной БД вложенные объекты вынесены в отдельные таблицы со связью 1:1 (`user_addresses`, `user_banks`, `user_companies`, `user_hair`), массивы — в дочерние таблицы со связью 1:M, а теги — через промежуточные таблицы со связью M:N (`product_tags`, `post_tags`). Это устраняет дублирование и обеспечивает целостность данных.

---

## Итог

Все этапы практической работы выполнены:
1. Сервер подготовлен, приложение развёрнуто и доступно через SSH-туннель.
2. API DummyJSON изучен, запросы протестированы в Bruno, реализован модуль выгрузки.
3. Данные загружены в нормализованную БД SQLite.
4. Реализовано веб-приложение с авторизацией, ролями и отображением данных.
5. Оформлен отчёт и репозиторий.