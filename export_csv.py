import pandas as pd
from api_client import get_products, get_users, get_posts


def export_to_csv(
    data: list[dict],
    filename: str,
    drop_columns: list[str] | None = None,
) -> None:
    df = pd.DataFrame(data)

    if drop_columns:
        df = df.drop(columns=drop_columns, errors="ignore")

    print(f"\n--- {filename} ---")
    print(f"Размерность (shape): {df.shape}")
    print("Первые 5 строк (head):")
    print(df.head())

    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"Файл {filename} успешно сохранён.")


if __name__ == "__main__":
    export_to_csv(get_products(limit=0), "products.csv")
    export_to_csv(get_users(limit=0), "users.csv", drop_columns=["password"])
    export_to_csv(get_posts(limit=0), "posts.csv")