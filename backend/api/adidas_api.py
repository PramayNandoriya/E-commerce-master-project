import requests
from database import mysql
from api.utils import is_sportswear, is_valid_image


def fetch_adidas_products():
    print("Fetching adidas products...")
    try:
        resp = requests.get("https://dummyjson.com/products?limit=100")
        data = resp.json().get("products", [])
    except Exception as e:
        print("[✖] Failed to fetch adidas products:", e)
        return

    cursor = mysql.connection.cursor()

    print("🗑️ Deleting old adidas products...")
    cursor.execute("DELETE FROM products WHERE brand = 'adidas'")

    inserted = 0
    skipped = 0

    for p in data:
        title = p.get("title", "")
        category = p.get("category", "")
        tags = p.get("tags", [])
        brand = (p.get("brand") or "").lower()

        # Filter only adidas products (case-insensitive)
        if brand != "adidas":
            skipped += 1
            continue

        price = float(p.get("price", 0))
        image = p.get("thumbnail") or (p.get("images") or [None])[0]

        if not is_valid_image(image):
            print(f"🟥 Skipped (bad image): {title}")
            skipped += 1
            continue

        if not is_sportswear(title, category, tags):
            print(f"🟥 Skipped (non-sports): {title} [{category}]")
            skipped += 1
            continue

        cursor.execute("""
            INSERT INTO products (name, brand, price, image_url)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE price = VALUES(price), image_url = VALUES(image_url)
        """, (title, "adidas", price, image))
        inserted += 1

    mysql.connection.commit()
    cursor.close()
    print(f"[✔] adidas sync complete → Inserted: {inserted}, Skipped: {skipped}")
