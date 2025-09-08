import json
import os
from database import mysql


def fetch_local_products():
    print("📡 fetch from API (products.json)...")

    try:
        json_path = os.path.join(os.path.dirname(__file__), '..', 'products.json')
        with open(json_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except Exception as e:
        print("❌ Failed to load local API data:", e)
        return

    cursor = mysql.connection.cursor()

    print("🧹 Cleaning up old local-api products...")
    cursor.execute("DELETE FROM products WHERE brand = 'local-api'")

    inserted = 0
    skipped = 0

    for p in products:
        title = p.get("title") or p.get("name", "")  
        price = float(p.get("price", 0))
        image = ((p.get("images")[0] if p.get("images") else None)or p.get("imageUrl", None))
        brand = p.get("brand", "Unknown")


        cursor.execute("""
            INSERT INTO products (name, brand, price, image_url)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE price = VALUES(price), image_url = VALUES(image_url)
        """, (title, brand, price, image))
        inserted += 1

    mysql.connection.commit()
    cursor.close()
    print(f"[✔] Local API sync complete → Inserted: {inserted}, Skipped: {skipped}")
    return True  # 👈 Indicate success
