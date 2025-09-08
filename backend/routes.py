# backend/routes.py
from models.recommendation import get_clustered_products
from flask import request, jsonify
from database import mysql, bcrypt
from api.nike_api import fetch_nike_products
from api.adidas_api import fetch_adidas_products
from api.sports_api import fetch_sports_products
from api.local_api import fetch_local_products
from models.recommendation_cf import recommend_for_user


def register_routes(app):

    # Health Check
    @app.route("/")
    def health_check():
        return {"status": "E-commerce Hub API is running."}

    @app.route("/api/products", methods=["GET"])
    def get_products():
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, name, brand, price, image_url FROM products")
        rows = cursor.fetchall()
        cursor.close()

        products = []
        for row in rows:
            products.append({
                "id": row["id"],
                "name": row["name"],
                "brand": row["brand"],
                "price": row["price"],
                "image_url": row["image_url"]
            })
        return jsonify(products)

    @app.route("/api/products/<int:product_id>", methods=["GET"])
    def get_product(product_id):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, name, brand, price, image_url FROM products WHERE id = %s", (product_id,))
        row = cursor.fetchone()
        cursor.close()

        if row:
            product = {
                "id": row["id"],
                "name": row["name"],
                "brand": row["brand"],
                "price": row["price"],
                "image_url": row["image_url"]
            }
            return jsonify(product)
        else:
            return jsonify({"error": "Product not found"}), 404
        
        # === ADMIN ROUTES ===

     # ✅ Track user actions (view, cart, purchase)
    @app.route("/api/track", methods=["POST"])
    def track_action():
        data = request.get_json()
        user_id = data.get("user_id")
        product_id = data.get("product_id")
        action = data.get("action")

        if not all([user_id, product_id, action]):
            return jsonify({"error": "Missing fields"}), 400

        try:
            cursor = mysql.connection.cursor()
            cursor.execute("""
                INSERT INTO user_activity (user_id, product_id, action)
                VALUES (%s, %s, %s)
            """, (user_id, product_id, action))
            mysql.connection.commit()
            cursor.close()
            return jsonify({"message": "Activity tracked"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        
    @app.route("/api/recommendations/<user_id>", methods=["GET"])
    def personalized_recommendations(user_id):
        try:
            recommended_ids = recommend_for_user(user_id)
            if not recommended_ids:
                return jsonify([])

            cursor = mysql.connection.cursor()
            format_ids = ','.join(map(str, recommended_ids))
            cursor.execute(f"SELECT id, name, brand, price, image_url FROM products WHERE id IN ({format_ids})")
            rows = cursor.fetchall()
            cursor.close()

            products = []
            for row in rows:
                products.append({
                    "id": row["id"],
                    "name": row["name"],
                    "brand": row["brand"],
                    "price": row["price"],
                    "image_url": row["image_url"]
                })
            return jsonify(products)
        except Exception as e:
            return jsonify({"error": str(e)}), 500    


    @app.route("/api/admin/stats", methods=["GET"])
    def admin_stats():
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT COUNT(*) AS count FROM products")
        count_result = cursor.fetchone()
        cursor.close()
        return jsonify({
            "product_count": count_result["count"]
        })

    @app.route("/api/admin/products", methods=["GET"])
    def admin_products():
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, name, brand, price FROM products ORDER BY id DESC LIMIT 20")
        rows = cursor.fetchall()
        cursor.close()

        return jsonify(rows)


    # Trigger Nike sync
    @app.route("/api/sync/nike", methods=["GET" , "POST"])
    def sync_nike():
        try:
            fetch_nike_products()
            return jsonify({"status": "Nike sync completed"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # Trigger Adidas sync
    @app.route("/api/sync/adidas", methods=["GET", "POST"])
    def sync_adidas():
        try:
            fetch_adidas_products()
            return jsonify({"status": "Adidas sync completed"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        
    @app.route("/api/sync/sports", methods=["GET", "POST"])
    def sync_sports():
        fetch_sports_products()
        return jsonify({"status": "Sportswear products synced"}), 200
    

    @app.route("/api/sync/local", methods=["GET"])
    def sync_local_products():
        success = fetch_local_products()
        if not success:
            return jsonify({"message": "Failed to load local products."}), 500
        return jsonify({"message": "Local API products synced."})

    # Register user with password hashing and DB insert
    @app.route("/api/users/register", methods=["POST"])
    def register_user():
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")

        if not all([name, email, password]):
            return jsonify({"error": "Missing fields"}), 400

        # Hash the password
        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        try:
            cursor = mysql.connection.cursor()
            cursor.execute("""
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
            """, (name, email, hashed_pw))
            mysql.connection.commit()
            cursor.close()
            return jsonify({"message": "User registered"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        

    # Login user by verifying hashed password
    @app.route("/api/users/login", methods=["POST"])
    def login_user():
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        if not all([email, password]):
            return jsonify({"error": "Missing fields"}), 400

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()

        if user and bcrypt.check_password_hash(user["password"], password):
            return jsonify({"message": "Login successful"}), 200
        else:
            return jsonify({"error": "Invalid email or password"}), 401
        
    @app.route("/api/recommend", methods=["GET"])
    def recommend_products():
        try:
            clustered = get_clustered_products()
            return jsonify(clustered), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500


