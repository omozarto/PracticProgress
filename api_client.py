import time
import requests

BASE_URL = "https://dummyjson.com"


def _request_with_retries(
    method: str,
    url: str,
    params: dict | None = None,
    json_data: dict | None = None,
    max_retries: int = 3,
    timeout: int = 10,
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

            # Ошибки клиента (4xx) — повторять бессмысленно
            if 400 <= response.status_code < 500:
                print(f"[Ошибка {response.status_code}] Клиентская ошибка для {url}: {response.text}")
                response.raise_for_status()

            # Ошибки сервера (5xx) — делаем повтор с паузой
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
    """
    Получение товаров.
    limit=0 — полная выгрузка всех товаров, skip — смещение для пагинации.
    """
    start_time = time.perf_counter()
    url = f"{BASE_URL}/products"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("products", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'products' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def get_users(limit: int = 0, skip: int = 0) -> list[dict]:
    """Получение пользователей (поддерживает limit=0 и skip)."""
    start_time = time.perf_counter()
    url = f"{BASE_URL}/users"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("users", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'users' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def get_posts(limit: int = 0, skip: int = 0) -> list[dict]:
    """Получение постов (поддерживает limit=0 и skip)."""
    start_time = time.perf_counter()
    url = f"{BASE_URL}/posts"
    data = _request_with_retries("GET", url, params={"limit": limit, "skip": skip})
    items = data.get("posts", [])
    elapsed = time.perf_counter() - start_time
    print(f"Выгружено 'posts' (limit={limit}, skip={skip}): {len(items)} шт. за {elapsed:.2f} сек.")
    return items


def login(username: str, password: str) -> dict:
    """Авторизация пользователя через DummyJSON API."""
    url = f"{BASE_URL}/auth/login"
    payload = {"username": username, "password": password}
    return _request_with_retries("POST", url, json_data=payload)


def get_user_carts(user_id: int) -> list[dict]:
    """Получение корзин конкретного пользователя."""
    url = f"{BASE_URL}/users/{user_id}/carts"
    data = _request_with_retries("GET", url)
    return data.get("carts", [])


def get_user_posts(user_id: int) -> list[dict]:
    """Получение постов конкретного пользователя."""
    url = f"{BASE_URL}/users/{user_id}/posts"
    data = _request_with_retries("GET", url)
    return data.get("posts", [])


def get_post_comments(post_id: int) -> list[dict]:
    """Получение комментариев конкретного поста."""
    url = f"{BASE_URL}/posts/{post_id}/comments"
    data = _request_with_retries("GET", url)
    return data.get("comments", [])


if __name__ == "__main__":
    # Быстрая проверка новых функций
    products = get_products(limit=5, skip=0)
    print(f"Пример товара: {products[0]['title']}")
    print(f"Корзин у user 1: {len(get_user_carts(1))}")
    print(f"Постов у user 1: {len(get_user_posts(1))}")
    print(f"Комментариев у post 1: {len(get_post_comments(1))}")