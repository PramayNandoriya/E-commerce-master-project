import requests
from database import mysql
from api.utils import is_sportswear, is_valid_image


def fetch_sports_products():
    return 
    # print("Fetching sportswear products from escuelajs API...")
    # try:
    #     resp = requests.get("https://api.escuelajs.co/api/v1/products")
    #     products = resp.json()
    # except Exception as e:
    #     print("[✖] Failed to fetch sports products:", e)
    #     return

    # cursor = mysql.connection.cursor()

    # print("🗑️ Deleting previously fetched sportswear...")
    # cursor.execute("DELETE FROM products WHERE brand = 'Generic'")

    # inserted = 0
    # skipped = 0

    # for p in products:
    #     title = p.get("title", "")
    #     description = p.get("description", "")
    #     category = p.get("category", {}).get("name", "")
    #     tags = [category]
    #     price = float(p.get("price", 0))
    #     images = p.get("images", [])
    #     image = images[0] if images else None

    #     if not is_valid_image(image):
    #         print(f"🟥 Skipped (bad image): {title}")
    #         skipped += 1
    #         continue

    #     if not is_sportswear(title + " " + description, category, tags):
    #         print(f"🟥 Skipped (non-sports): {title}")
    #         skipped += 1
    #         continue

    #     cursor.execute("""
    #         INSERT INTO products (name, brand, price, image_url)
    #         VALUES (%s, %s, %s, %s)
    #         ON DUPLICATE KEY UPDATE price = VALUES(price), image_url = VALUES(image_url)
    #     """, (title, "Generic", price, image))
    #     inserted += 1

    # mysql.connection.commit()
    # cursor.close()
    # print(f"[✔] Sportswear sync complete → Inserted: {inserted}, Skipped: {skipped}")
