from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt

mysql = MySQL()
bcrypt = Bcrypt()

def init_extensions(app):
    """Initialize MySQL and Bcrypt with the Flask app."""
    mysql.init_app(app)
    bcrypt.init_app(app)
