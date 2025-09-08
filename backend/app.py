# backend/app.py

from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

from database import mysql, bcrypt, init_extensions

# Load environment variables from .env
load_dotenv()

def create_app():
    app = Flask(__name__)
    CORS(app)

    # MySQL Configuration
    app.config['MYSQL_HOST'] = os.getenv("MYSQL_HOST", "localhost")
    app.config['MYSQL_USER'] = os.getenv("MYSQL_USER", "root")
    app.config['MYSQL_PASSWORD'] = os.getenv("MYSQL_PASSWORD", "")
    app.config['MYSQL_DB'] = os.getenv("MYSQL_DB", "ecommerce_hub")
    app.config['MYSQL_CURSORCLASS'] = "DictCursor"

    # Initialize extensions
    init_extensions(app)

    # Register routes (after app is ready)
    from routes import register_routes
    register_routes(app)

    return app

# Run if executed directly
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
