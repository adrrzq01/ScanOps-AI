import os

def fix_auth():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(root_dir, "backend")
    auth_file = os.path.join(backend_dir, "auth.py")
    
    code = r'''from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import sqlite3
import os

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

# Database helper
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "vuln_logs.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_users_table():
    """Create users table if not exists"""
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    # Create default admin if not exists (Password: admin123)
    # Hash generated via bcrypt
    default_hash = bcrypt.generate_password_hash("admin123").decode('utf-8')
    try:
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', default_hash))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()

@auth_bp.route('/login', methods=['POST'])
def login():
    username = request.json.get('username', None)
    password = request.json.get('password', None)

    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()

    if user and bcrypt.check_password_hash(user['password'], password):
        # Create JWT Token
        access_token = create_access_token(identity=username)
        return jsonify(access_token=access_token), 200
    else:
        return jsonify({"msg": "Invalid credentials"}), 401

@auth_bp.route('/register', methods=['POST'])
def register():
    # Helper to add new users (Optional)
    username = request.json.get('username')
    password = request.json.get('password')
    
    if not username or not password:
        return jsonify({"msg": "Missing username or password"}), 400

    pw_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    try:
        conn = get_db()
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, pw_hash))
        conn.commit()
        return jsonify({"msg": "User created"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
'''
    with open(auth_file, "w") as f:
        f.write(code)
    
    print(f"✅ Created {auth_file}")

if __name__ == "__main__":
    fix_auth()