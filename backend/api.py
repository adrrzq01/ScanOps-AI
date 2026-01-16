from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required
from backend.auth import auth_bp, bcrypt, init_users_table
from backend.scanners.port_scanner import PortScanner
from backend.analyzers.universal_scanner import UniversalScanner
from backend.analyzers.dependency_scanner import DependencyScanner
from backend.analyzers.android_scanner import AndroidScanner
from backend.analyzers.complexity_scanner import ComplexityScanner
from backend.analyzers.license_scanner import LicenseScanner
from backend.analyzers.repo_cloner import RepoCloner
from backend.analyzers.multi_language_scanner import MultiLanguageScanner
from backend.ai_engine import AIEngine
from rich.console import Console
from backend.exploits.sql_injection import SQLInjector
from backend.exploits.xss_tester import XSSTester
from backend.exploits.auth_bruteforce import AuthBruteforcer
from backend.database.db_manager import DBManager
from backend.validators import validate_ip, validate_url, validate_path, validate_github_url, ValidationError
from backend.permissions import PermissionManager
import sqlite3
import os
import zipfile
import shutil
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173", "http://127.0.0.1:5173"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-secret-change-me")
jwt = JWTManager(app)
bcrypt.init_app(app)
app.register_blueprint(auth_bp, url_prefix='/auth')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "vuln_logs.db")
console = Console()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/logs', methods=['GET'])
@jwt_required()
def get_logs():
    if not os.path.exists(DB_PATH):
        return jsonify({"error": "Database not found"}), 404
    try:
        from backend.database.connection_pool import db_pool
        with db_pool.get_connection() as conn:
            logs = conn.execute('SELECT * FROM logs ORDER BY id DESC').fetchall()
        return jsonify([dict(row) for row in logs])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scan', methods=['POST'])
@jwt_required()
def run_scan():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    data = request.json or {}
    target = data.get('target')
    if not target:
        return jsonify({"error": "Target required"}), 400
    try:
        PortScanner().scan(target)
        return jsonify({"msg": "Scan completed"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/audit', methods=['POST'])
@jwt_required()
def run_audit():
    data = request.json
    path = data.get('path')
    cleanup = data.get('cleanup', False)
    
    if not path: return jsonify({"error": "Path required"}), 400
    try:
        AndroidScanner().scan_path(path)
        UniversalScanner().scan_path(path)
        DependencyScanner().scan_path(path)
        ComplexityScanner().scan_path(path)
        LicenseScanner().scan_path(path)
        
        if cleanup and os.path.exists(path):
            shutil.rmtree(path)
            
        return jsonify({"msg": "Audit completed"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze/code', methods=['POST'])
@jwt_required()
def analyze_code():
    data = request.json
    return jsonify(AIEngine().analyze_code(data.get('code'), data.get('language', 'python')))

@app.route('/api/analyze/logs', methods=['POST'])
@jwt_required()
def analyze_logs():
    return jsonify(AIEngine().analyze_logs())

@app.route('/api/chat', methods=['POST'])
@jwt_required()
def chat_ai():
    data = request.json
    return jsonify(AIEngine().chat(data.get('message'), data.get('history', [])))

@app.route('/api/files/tree', methods=['POST'])
@jwt_required()
def get_file_tree():
    path = request.json.get('path')
    if not path: return jsonify({"error": "Path required"}), 400
    if not os.path.exists(path): return jsonify({"error": "Path not found"}), 404
    
    def build_tree(dir_path):
        tree = []
        try:
            entries = sorted(os.scandir(dir_path), key=lambda e: (not e.is_dir(), e.name))
            for entry in entries:
                if entry.name.startswith('.') and entry.name != '.env': continue
                node = {
                    "name": entry.name,
                    "path": entry.path,
                    "type": "directory" if entry.is_dir() else "file"
                }
                if entry.is_dir():
                    node["children"] = build_tree(entry.path)
                tree.append(node)
        except PermissionError:
            pass
        return tree

    return jsonify(build_tree(path))

@app.route('/api/files/content', methods=['POST'])
@jwt_required()
def get_file_content():
    path = request.json.get('path')
    if not path: return jsonify({"error": "Path required"}), 400
    if not os.path.exists(path): return jsonify({"error": "File not found"}), 404
    
    try:
        if os.path.getsize(path) > 1024 * 1024:
            return jsonify({"error": "File too large"}), 400
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        return jsonify({"content": content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/upload/zip', methods=['POST'])
@jwt_required()
def upload_zip():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = secure_filename(file.filename)
        upload_folder = os.path.join(BASE_DIR, "temp_uploads")
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
            
        zip_path = os.path.join(upload_folder, filename)
        file.save(zip_path)
        
        extract_path = os.path.join(upload_folder, os.path.splitext(filename)[0])
        if os.path.exists(extract_path):
            shutil.rmtree(extract_path)
        os.makedirs(extract_path)
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)
            os.remove(zip_path)
            return jsonify({"path": extract_path}), 200
        except Exception as e:
            return jsonify({"error": f"Failed to extract: {str(e)}"}), 500
            
    return jsonify({"error": "Invalid file"}), 400

@app.route('/api/attack', methods=['POST'])
@jwt_required()
def run_attack():
    data = request.json
    url = data.get('url')
    vectors = data.get('vectors', {})
    
    if not url: return jsonify({"error": "URL required"}), 400
    try:
        run_all = not vectors
        
        if run_all or vectors.get('sqli'):
            SQLInjector().scan(url)
        if run_all or vectors.get('xss'):
            XSSTester().scan(url)
        if run_all or vectors.get('dirbust'):
            DirBuster().scan(url)
        if run_all or vectors.get('bruteforce'):
            AuthBruteforcer().scan(url)
            
        return jsonify({"msg": "Attack simulation completed"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/logs', methods=['DELETE'])
@jwt_required()
def clear_logs():
    try:
        DBManager().clear_logs()
        return jsonify({"msg": "Logs cleared successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def run_api():
    init_users_table()
    print("🚀 Starting VulnSight API Server on port 5001...")
    app.run(port=5001, debug=True)

if __name__ == '__main__':
    run_api()
