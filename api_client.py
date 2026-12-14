import time
import requests

BASE_URL = "https://dummyjson.com"


def _request_with_retries(url: str, params: dict, max_retries: int = 3, timeout: int = 10) -> dict:
    """Выполняет GET-запрос с обработкой ошибок 4xx/5xx и повторными попытками."""
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, params=params, timeout=timeout)

            # Ошибки клиента (4xx) — повторять бессмысленно, сразу прерываем
            if 400 <= response.status_code < 500:
                print(f"[Ошибка {response.status_code}] Клиентская ошибка для {url}: {response.text}")
                response.raise_for_status()

            # Ошибки сервера (5xx) — пробуем повторить
            if response.status_code >= 500:
                print(f"[Ошибка {response.status_code}] Серверная ошибка (попытка {attempt}/{max_retries})")
                if attempt == max_retries:
                    response.raise_for_status()
                time.sleep(attempt)
                continue

            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"[Сбой сети] {e} (попытка {attempt}/{max_retries})")
            if attempt == max_retries:
                raise
            time.sleep(attempt)

    return {}


def _fetch_all(endpoint: str, data_key: str, limit: int = 30) -> list[dict]:
    """Выгружает все записи с помощью пагинации (limit/skip) и замеряет время."""
    start_time = time.perf_counter()
    url = f"{BASE_URL}/{endpoint}"
    all_items = []
    skip = 0

    while True:
        data = _request_with_retries(url, params={"limit": limit, "skip": skip})
        items = data.get(data_key, [])
        if not items:
            break

        all_items.extend(items)
        total = data.get("total", len(all_items))
        skip += limit

        if skip >= total:
            break

    elapsed = time.perf_counter() - start_time
    print(f"Выгружено '{endpoint}': {len(all_items)} записей за {elapsed:.2f} сек.")
    return all_items


def get_products() -> list[dict]:
    return _fetch_all("products", "products")


def get_users() -> list[dict]:
    return _fetch_all("users", "users")


def get_posts() -> list[dict]:
    return _fetch_all("posts", "posts")


def get_carts() -> list[dict]:
    return _fetch_all("carts", "carts")


if __name__ == "__main__":
    # Быстрая проверка работы модуля
    products = get_products()
    print(f"Пример первого товара: {products[0]['title']}")