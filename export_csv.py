import pandas as pd
from api_client import get_products, get_users, get_posts


def export_to_csv(data: list[dict], filename: str) -> None:
    df = pd.DataFrame(data)
    print(f"\n--- {filename} ---")
    print(f"Размерность (shape): {df.shape}")
    print("Первые 5 строк (head):")
    print(df.head())

    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"Файл {filename} успешно сохранён.")


if __name__ == "__main__":
    export_to_csv(get_products(), "products.csv")
    export_to_csv(get_users(), "users.csv")
    export_to_csv(get_posts(), "posts.csv")