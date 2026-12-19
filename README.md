# Прогресс Агро — веб-приложение для отображения данных из DummyJSON

**Учебный проект по практической работе:** выгрузка данных из внешнего API (DummyJSON), загрузка в СУБД SQLite и отображение в web-приложении с авторизацией.

![Главная страница](screenshots/site/12_home.jpeg)

---

## О проекте

Веб-приложение на Python/Flask с авторизацией и ролями, отображающее данные из SQLite, которые были выгружены из внешнего API DummyJSON и нормализованы.

**Стек:**
- Backend: Python, Flask, SQLite
- Frontend: HTML, CSS, Jinja2
- API: DummyJSON (requests)
- Данные: pandas (CSV), SQLite (нормализованная схема)
- Деплой: Ubuntu, SSH, NGINX (префикс `/service`), SSH-туннель

---

## Команда и роли

| Участник | Роль |
|---|---|
| Прохорович Дарья | Руководитель, веб-разработка (фронтенд + бэкенд), настройка сервера, деплой |
| Куксенко Никодим | Проектирование и загрузка БД SQLite |
| Лесников Сергей  | Разработка модуля работы с API и выгрузки CSV |

---

## Возможности

- Авторизация с хешированием паролей (`werkzeug.security`) и ролями: администратор, владелец, пользователь.
- Системный администратор задан в `config.py` (не в БД).
- Защита маршрутов: доступ к данным только после входа.
- Каталог товаров: фильтры по категории и цене, сортировка (ID, цена, рейтинг), пагинация, выбор отображаемых столбцов.
- Карточка товара с тегами (M:N через `product_tags`).
- Корзины с расшифровкой позиций (JOIN `cart_items → products`).
- Посты с авторами (JOIN `posts → users`).
- Сравнение данных API и БД (`/compare`).
- Экспорт CSV (`/export/products`).

---

## Скриншоты

### Главная
![Главная](screenshots/site/12_home.jpeg)

### Авторизация
![Вход](screenshots/site/13_login.jpeg)

### Каталог товаров
![Товары](screenshots/site/14_products.jpeg)

### Каталог товаров с фильтрами
![Товары с фильтрами](screenshots/site/14_products_filters.jpeg)

### Корзины (JOIN)
![Корзины](screenshots/site/15_carts.jpeg)

### Посты
![Посты](screenshots/site/16_posts.jpeg)

### Сравнение API и БД
![Сравнение](screenshots/site/17_compare.jpeg)

### Карточка товара
![Карточка товара](screenshots/site/18_product_card.jpeg)

### О компании
![О компании](screenshots/site/19_about.jpeg)

### Пользователи
![Пользователи](screenshots/site/20_users.jpeg)

---

## Структура проекта
```
practice/
├── app.py                 # Flask-приложение
├── config.py              # Конфигурация (SECRET_KEY, админ)
├── db_users.py            # Авторизация приложения (users.db)
├── db.py                  # Схема БД SQLite
├── load_data.py           # Загрузка данных в БД
├── check_db.py            # Контрольные запросы
├── api_client.py          # Работа с DummyJSON
├── export_csv.py          # Выгрузка CSV через pandas
├── requirements.txt       # Зависимости
├── fixtures/              # JSON-данные из API
├── templates/             # HTML-шаблоны Jinja2
├── static/                # CSS, изображения, script.js
├── screenshots/
│   ├── bruno/             # 9 скриншотов Bruno
│   ├── site/              # скриншоты страниц сайта
│   ├── 10_export_csv.png
│   └── 11_check_db.png
├── report.md              # Отчёт по практике
└── README.md              # Описание проекта
```
---



Приложение доступно по адресу: `http://127.0.0.1:5000`

---

## Отчёт

Полный отчёт по практике — в файле [`report.md`](report.md).
