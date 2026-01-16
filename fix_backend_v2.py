import os
import json

def fix_backend_v2():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(root_dir, "backend")
    rules_dir = os.path.join(backend_dir, "rules")
    analyzers_dir = os.path.join(backend_dir, "analyzers")
    scanners_dir = os.path.join(backend_dir, "scanners")
    exploits_dir = os.path.join(backend_dir, "exploits")
    database_dir = os.path.join(backend_dir, "database")
    
    # 1. Create Directories
    os.makedirs(rules_dir, exist_ok=True)
    os.makedirs(analyzers_dir, exist_ok=True)
    os.makedirs(scanners_dir, exist_ok=True)
    os.makedirs(exploits_dir, exist_ok=True)
    os.makedirs(database_dir, exist_ok=True)

    # 1.1 Create __init__.py files
    for d in [backend_dir, rules_dir, analyzers_dir, scanners_dir, exploits_dir, database_dir]:
        init_file = os.path.join(d, "__init__.py")
        if not os.path.exists(init_file):
            open(init_file, "w").close()

    # 2. Create JSON Rules
    rules = {
        "python_rules.json": [
            {
                "id": "PY-PICKLE-DESERIALIZATION",
                "severity": "HIGH",
                "languages": [".py"],
                "patterns": ["pickle\\.load\\(", "cPickle\\.load\\("],
                "description": "Insecure deserialization detected. This allows Remote Code Execution (RCE).",
                "remediation": "Use JSON or HMAC signatures to verify data integrity."
            },
            {
                "id": "PY-EVAL-INJECTION",
                "severity": "CRITICAL",
                "languages": [".py"],
                "patterns": ["eval\\(", "exec\\("],
                "description": "Dynamic code execution detected. User input in eval() leads to RCE.",
                "remediation": "Avoid eval(). Use ast.literal_eval() if strictly necessary."
            }
        ],
        "javascript_rules.json": [
            {
                "id": "JS-DANGEROUS-HTML",
                "severity": "MEDIUM",
                "languages": [".js", ".jsx", ".ts", ".tsx"],
                "patterns": ["dangerouslySetInnerHTML", "\\.innerHTML\\s*="],
                "description": "Potential Cross-Site Scripting (XSS) vector via direct DOM manipulation.",
                "remediation": "Use textContent or a sanitization library like DOMPurify."
            }
        ],
        "secrets.json": [
            {
                "id": "SECRET-AWS-KEY",
                "severity": "CRITICAL",
                "languages": ["*"],
                "patterns": ["AKIA[0-9A-Z]{16}"],
                "description": "Hardcoded AWS Access Key detected.",
                "remediation": "Revoke this key immediately. Use environment variables."
            }
        ],
        "performance_rules.json": [
            {
                "id": "PERF-N-PLUS-1",
                "severity": "MEDIUM",
                "languages": [".py", ".js"],
                "patterns": ["for .* in .*:", "\\.objects\\.get\\(", "await .*\\.findUnique"],
                "description": "Potential N+1 query problem in loop.",
                "remediation": "Use select_related, prefetch_related, or batching."
            },
            {
                "id": "CODE-DEAD",
                "severity": "LOW",
                "languages": ["*"],
                "patterns": ["TODO:", "FIXME:", "console\\.log\\("],
                "description": "Technical debt or debug code detected.",
                "remediation": "Review and remove before production."
            }
        ]
    }

    for filename, content in rules.items():
        with open(os.path.join(rules_dir, filename), 'w') as f:
            json.dump(content, f, indent=2)
    print("✅ Rules created.")

    # 2.5 Create DB Manager
    db_manager_code = r'''import sqlite3
import os

class DBManager:
    def __init__(self):
        # Ensure the database file is stored in backend/database/
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(base_dir, "vuln_logs.db")
        
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.create_table()

    def create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_type TEXT,
            target TEXT,
            result TEXT,
            severity TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.conn.execute(query)
        self.conn.commit()

    def log_vuln(self, scan_type, target, result, severity="INFO"):
        query = "INSERT INTO logs (scan_type, target, result, severity) VALUES (?, ?, ?, ?)"
        self.conn.execute(query, (scan_type, target, result, severity))
        self.conn.commit()

    def clear_logs(self):
        self.conn.execute("DELETE FROM logs")
        self.conn.commit()
'''
    with open(os.path.join(database_dir, "db_manager.py"), 'w') as f:
        f.write(db_manager_code)

    # 3. Create Universal Scanner
    universal_scanner_code = r'''import os
import json
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class UniversalScanner:
    def __init__(self):
        self.rules = []
        self.load_rules()

    def load_rules(self):
        """Loads all JSON rule files from backend/rules/"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        rules_dir = os.path.join(base_dir, "rules")
        
        if not os.path.exists(rules_dir):
            os.makedirs(rules_dir)
            return

        for filename in os.listdir(rules_dir):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(rules_dir, filename), 'r') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            self.rules.extend(data)
                except Exception as e:
                    console.print(f"[red]Failed to load rule {filename}: {e}[/red]")

    def scan_path(self, path):
        console.print(f"[bold blue]🔍 Starting Universal SAST Scan on: {path}[/bold blue]")
        
        if not os.path.exists(path):
            console.print(f"[bold red]❌ Path not found: {path}[/bold red]")
            return

        for root, _, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                self._scan_file(file_path)

    def _scan_file(self, file_path):
        _, ext = os.path.splitext(file_path)
        
        # Filter rules that apply to this file extension (or "*")
        applicable_rules = [
            r for r in self.rules 
            if "*" in r['languages'] or ext in r['languages']
        ]

        if not applicable_rules:
            return

        try:
            with open(file_path, "r", errors="ignore") as f:
                lines = f.readlines()
                
            for i, line in enumerate(lines):
                for rule in applicable_rules:
                    for pattern in rule['patterns']:
                        if re.search(pattern, line):
                            self._report_finding(file_path, i + 1, line.strip(), rule)
        except Exception:
            pass

    def _report_finding(self, file_path, line_num, code_snippet, rule):
        filename = os.path.basename(file_path)
        msg = f"[{rule['id']}] {rule['description']}"
        
        console.print(f"[bold red]Found {rule['id']}[/bold red] in {filename}:{line_num}")
        console.print(f"   └── Snippet: [yellow]{code_snippet[:50]}...[/yellow]")
        console.print(f"   └── Fix: [green]{rule['remediation']}[/green]")
        
        db.log_vuln("SAST", f"{filename}:{line_num}", msg, rule['severity'])
'''
    with open(os.path.join(analyzers_dir, "universal_scanner.py"), 'w') as f:
        f.write(universal_scanner_code)

    # 4. Create Dependency Scanner
    dep_scanner_code = r'''import os
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class DependencyScanner:
    def __init__(self):
        self.known_bad = {
            "python": {
                "requests": {"max_safe": "2.31.0", "cve": "CVE-2023-32681"},
                "flask": {"max_safe": "2.0.0", "cve": "CVE-2023-XXXX"}
            }
        }

    def scan_path(self, path):
        console.print(f"[bold blue]📦 Starting Dependency Scan (SCA)...[/bold blue]")
        for root, _, files in os.walk(path):
            if "requirements.txt" in files:
                self._scan_python_reqs(os.path.join(root, "requirements.txt"))

    def _scan_python_reqs(self, file_path):
        try:
            with open(file_path, "r") as f:
                for line in f:
                    match = re.match(r"^([a-zA-Z0-9\-_]+)[=><]+([0-9\.]+)", line.strip())
                    if match:
                        pkg, ver = match.groups()
                        self._check_version("python", pkg, ver, file_path)
        except Exception:
            pass

    def _check_version(self, ecosystem, pkg, ver, file_path):
        vuln_info = self.known_bad.get(ecosystem, {}).get(pkg)
        if vuln_info and ver < vuln_info['max_safe']:
            msg = f"{pkg} {ver} < {vuln_info['max_safe']} ({vuln_info['cve']})"
            console.print(f"[bold red]🚨 {msg}[/bold red]")
            db.log_vuln("SCA", os.path.basename(file_path), msg, "HIGH")
'''
    with open(os.path.join(analyzers_dir, "dependency_scanner.py"), 'w') as f:
        f.write(dep_scanner_code)

    # 5. Create Android Scanner
    android_scanner_code = r'''import os
import subprocess
import shutil
import xml.etree.ElementTree as ET
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class AndroidScanner:
    def scan_path(self, path):
        # 1. Look for APKs and decompile
        for root, _, files in os.walk(path):
            for file in files:
                if file.endswith(".apk"):
                    self._decompile_apk(os.path.join(root, file))

        # 2. Analyze Manifests and Source Code
        for root, _, files in os.walk(path):
            if "AndroidManifest.xml" in files:
                self._analyze_manifest(os.path.join(root, "AndroidManifest.xml"))
            
            for file in files:
                if file.endswith((".java", ".kt")):
                    self._analyze_code(os.path.join(root, file))

    def _decompile_apk(self, apk_path):
        console.print(f"[bold blue]📦 Found APK: {apk_path}. Attempting decompilation...[/bold blue]")
        output_dir = apk_path + "_decompiled"
        
        if os.path.exists(output_dir):
            return # Already decompiled
            
        # Try JADX (Must be installed on system)
        try:
            # -d: output directory
            subprocess.check_call(["jadx", "-d", output_dir, apk_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            console.print(f"[green]✅ Decompiled to {output_dir}[/green]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "Decompilation successful", "INFO")
        except FileNotFoundError:
            console.print("[yellow]⚠️  JADX not found. Install JADX to enable APK analysis.[/yellow]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "JADX tool not found", "INFO")
        except subprocess.CalledProcessError:
            console.print("[red]❌ Decompilation failed.[/red]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "Decompilation failed", "LOW")

    def _analyze_manifest(self, file_path):
        console.print(f"[bold blue]🤖 Analyzing Android Manifest: {file_path}[/bold blue]")
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            ns = {'android': 'http://schemas.android.com/apk/res/android'}
            
            # Check for debuggable app
            app_elem = root.find("application")
            if app_elem is not None:
                debuggable = app_elem.get(f"{{{ns['android']}}}debuggable")
                if debuggable == "true":
                    db.log_vuln("Android Audit", "AndroidManifest.xml", "App is debuggable (RCE Risk)", "CRITICAL")

            dangerous_perms = ["android.permission.SEND_SMS", "android.permission.READ_CONTACTS", 
                               "android.permission.ACCESS_FINE_LOCATION", "android.permission.RECORD_AUDIO"]
            for perm in root.findall("uses-permission"):
                name = perm.get(f"{{{ns['android']}}}name")
                if name in dangerous_perms:
                    db.log_vuln("Android Audit", "AndroidManifest.xml", f"Dangerous: {name}", "MEDIUM")
        except Exception:
            pass

    def _analyze_code(self, file_path):
        try:
            with open(file_path, 'r', errors='ignore') as f:
                content = f.read()
            if "setJavaScriptEnabled(true)" in content:
                db.log_vuln("Android Code", os.path.basename(file_path), "Insecure WebView (JS Enabled)", "HIGH")
            if "MODE_WORLD_READABLE" in content:
                db.log_vuln("Android Code", os.path.basename(file_path), "Insecure File Mode (World Readable)", "HIGH")
        except:
            pass
'''
    with open(os.path.join(analyzers_dir, "android_scanner.py"), 'w') as f:
        f.write(android_scanner_code)

    # 5.1 Create Complexity Scanner
    complexity_code = r'''import os
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class ComplexityScanner:
    def scan_path(self, path):
        console.print(f"[bold blue]🧠 Starting Complexity Analysis...[/bold blue]")
        for root, _, files in os.walk(path):
            for file in files:
                if file.endswith(".py"):
                    self._analyze_python(os.path.join(root, file))
                elif file.endswith(".js") or file.endswith(".jsx"):
                    self._analyze_js(os.path.join(root, file))

    def _analyze_python(self, file_path):
        try:
            with open(file_path, "r", errors="ignore") as f:
                content = f.read()
            
            # Simple Cyclomatic Complexity: 1 + count(branching logic)
            branches = len(re.findall(r"\b(if|elif|for|while|except|with)\b", content))
            complexity = 1 + branches
            
            if complexity > 15:
                msg = f"High Cyclomatic Complexity: {complexity} (Hard to maintain)"
                db.log_vuln("Code Quality", os.path.basename(file_path), msg, "LOW")
        except:
            pass

    def _analyze_js(self, file_path):
        pass
'''
    with open(os.path.join(analyzers_dir, "complexity_scanner.py"), 'w') as f:
        f.write(complexity_code)

    # 5.2 Create License Scanner
    license_code = r'''import os
import json
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class LicenseScanner:
    def scan_path(self, path):
        console.print(f"[bold blue]📜 Starting License Check...[/bold blue]")
        
        license_found = False
        for root, _, files in os.walk(path):
            for file in files:
                if file.lower() in ["license", "license.txt", "copying", "copying.txt"]:
                    license_found = True
                    db.log_vuln("License Check", file, "License file found", "INFO")
                
                if file == "package.json":
                    self._check_npm_license(os.path.join(root, file))

        if not license_found:
             db.log_vuln("License Check", "Project", "No LICENSE file found (Legal Risk)", "MEDIUM")

    def _check_npm_license(self, file_path):
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                license_type = data.get("license", "Unknown")
                db.log_vuln("License Check", "package.json", f"NPM License: {license_type}", "INFO")
        except:
            pass
'''
    with open(os.path.join(analyzers_dir, "license_scanner.py"), 'w') as f:
        f.write(license_code)

    # 6. Create Auth Module
    auth_code = r'''from flask import Blueprint, request, jsonify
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
    with open(os.path.join(backend_dir, "auth.py"), 'w') as f:
        f.write(auth_code)

    # 7. Create Port Scanner
    port_scanner_code = r'''import nmap
from rich.console import Console
from rich.table import Table
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class PortScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()

    def scan(self, target, ports="1-1000"):
        console.print(f"[bold blue]🚀 Starting Scan on {target} (Ports: {ports})[/bold blue]")
        
        try:
            # -sV: Service Version Detection
            self.nm.scan(target, ports, arguments='-sV')
            
            if target not in self.nm.all_hosts():
                console.print(f"[bold red]❌ Host {target} seems down.[/bold red]")
                return

            # Display Results
            for proto in self.nm[target].all_protocols():
                table = Table(title=f"Protocol: {proto.upper()}")
                table.add_column("Port", style="cyan")
                table.add_column("State", style="green")
                table.add_column("Service", style="magenta")
                table.add_column("Version", style="yellow")

                lport = self.nm[target][proto].keys()
                for port in sorted(lport):
                    service = self.nm[target][proto][port]
                    table.add_row(
                        str(port),
                        service['state'],
                        service['name'],
                        f"{service['product']} {service['version']}"
                    )
                    db.log_vuln("Port Scan", target, f"Open Port: {port} ({service['name']})", "INFO")
                
                console.print(table)

        except Exception as e:
            console.print(f"[bold red]❌ Error:[/bold red] {e}")
'''
    with open(os.path.join(scanners_dir, "port_scanner.py"), 'w') as f:
        f.write(port_scanner_code)

    # 8. Create Exploits (Stubs)
    exploit_base = r'''from backend.database.db_manager import DBManager

class {name}:
    def __init__(self):
        self.db = DBManager()
        
    def scan(self, url):
        # Simulation of {name}
        # In a real scenario, this would inject payloads
        self.db.log_vuln("{name}", url, "Exploit simulation run (Safe Mode)", "INFO")
'''
    
    if not os.path.exists(os.path.join(exploits_dir, "sql_injection.py")):
        with open(os.path.join(exploits_dir, "sql_injection.py"), 'w') as f:
            f.write(exploit_base.format(name="SQLInjector"))
        
    if not os.path.exists(os.path.join(exploits_dir, "xss_tester.py")):
        with open(os.path.join(exploits_dir, "xss_tester.py"), 'w') as f:
            f.write(exploit_base.format(name="XSSTester"))
        
    if not os.path.exists(os.path.join(exploits_dir, "dir_buster.py")):
        with open(os.path.join(exploits_dir, "dir_buster.py"), 'w') as f:
            f.write(exploit_base.format(name="DirBuster"))

    # 8.5 Create Validators
    validators_code = r'''import re

class ValidationError(Exception):
    pass

def validate_ip(ip):
    pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if not re.match(pattern, ip):
        raise ValidationError("Invalid IP address format")

def validate_url(url):
    if not url.startswith(("http://", "https://")):
        raise ValidationError("URL must start with http:// or https://")

def validate_path(path):
    # Basic check to ensure path isn't obviously malicious
    if ".." in path:
        raise ValidationError("Directory traversal detected")

def validate_github_url(url):
    if not url.startswith("https://github.com/"):
        raise ValidationError("Must be a valid GitHub URL")
'''
    with open(os.path.join(backend_dir, "validators.py"), 'w') as f:
        f.write(validators_code)

    # 8.6 Create Permissions Manager
    permissions_code = r'''import uuid
from datetime import datetime

class PermissionManager:
    @staticmethod
    def log_approved_operation(op_type, target, user):
        op_id = str(uuid.uuid4())
        print(f"[AUDIT] Operation {op_id}: {op_type} on {target} approved by {user} at {datetime.now()}")
        return op_id
'''
    with open(os.path.join(backend_dir, "permissions.py"), 'w') as f:
        f.write(permissions_code)

    # 8.7 Create Repo Cloner
    repo_cloner_code = r'''import os
import shutil
import subprocess
from backend.validators import validate_github_url

class RepoCloner:
    def __init__(self, clone_dir="cloned_repos"):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.clone_dir = os.path.join(self.base_dir, clone_dir)
        if not os.path.exists(self.clone_dir):
            os.makedirs(self.clone_dir)

    def clone_repo(self, repo_url):
        validate_github_url(repo_url)
        repo_name = repo_url.rstrip("/").split("/")[-1]
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]
            
        target_path = os.path.join(self.clone_dir, repo_name)
        
        # Clean up previous clone if exists
        if os.path.exists(target_path):
            shutil.rmtree(target_path)
            
        try:
            subprocess.check_call(["git", "clone", repo_url, target_path])
            return target_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to clone repository: {e}")
'''
    with open(os.path.join(analyzers_dir, "repo_cloner.py"), 'w') as f:
        f.write(repo_cloner_code)

    # 8.75 Create Auth Bruteforcer (Full Version)
    auth_brute_code = r'''import requests
from backend.database.db_manager import DBManager
from rich.console import Console
import time

console = Console()
db = DBManager()

class AuthBruteforcer:
    def __init__(self):
        self.db = DBManager()
        # Common default credentials
        self.default_credentials = [
            ("admin", "admin"),
            ("admin", "password"),
            ("admin", "123456"),
            ("root", "root"),
            ("root", "toor"),
            ("test", "test"),
            ("user", "password"),
            ("admin", "admin123"),
            ("administrator", "password"),
        ]

    def scan(self, url):
        console.print(f"[bold blue]🔐 Starting Auth Bruteforce on {url}[/bold blue]")
        
        if not url.startswith("http"):
            console.print("[red]❌ URL must start with http:// or https://[/red]")
            return

        # Try Form, Basic Auth, and API Key automatically
        self._bruteforce_form(url)
        self._bruteforce_basic_auth(url)
        self._bruteforce_api_key(url)

    def _bruteforce_form(self, url):
        """Brute force HTML form login"""
        for username, password in self.default_credentials:
            try:
                payload = {'username': username, 'password': password, 'email': username}
                r = requests.post(url, data=payload, timeout=5)
                
                # Success indicators
                if r.status_code == 200 and any(x in r.text.lower() for x in ['dashboard', 'welcome', 'logout', 'success']):
                    console.print(f"[bold red]🔥 CREDENTIALS FOUND (Form):[/bold red] {username}:{password}")
                    self.db.log_vuln("Auth Bruteforce", url, f"Form Creds: {username}:{password}", "CRITICAL")
                    return
                time.sleep(0.1)
            except requests.RequestException:
                pass

    def _bruteforce_basic_auth(self, url):
        """Brute force HTTP Basic Authentication"""
        for username, password in self.default_credentials:
            try:
                r = requests.get(url, auth=(username, password), timeout=5)
                if r.status_code == 200:
                    console.print(f"[bold red]🔥 CREDENTIALS FOUND (Basic):[/bold red] {username}:{password}")
                    self.db.log_vuln("Auth Bruteforce", url, f"Basic Auth: {username}:{password}", "CRITICAL")
                    return
                time.sleep(0.1)
            except requests.RequestException:
                pass

    def _bruteforce_api_key(self, url):
        """Brute force API key authentication"""
        keys = ["123456", "test", "demo", "key", "api", "secret"]
        headers_list = ["api_key", "apikey", "Authorization", "X-API-Key"]
        
        for header in headers_list:
            for key in keys:
                try:
                    headers = {header: key}
                    if header == "Authorization": headers[header] = f"Bearer {key}"
                    
                    r = requests.get(url, headers=headers, timeout=5)
                    if r.status_code == 200 and "error" not in r.text.lower():
                        console.print(f"[bold red]🔥 API KEY FOUND:[/bold red] {header}={key}")
                        self.db.log_vuln("Auth Bruteforce", url, f"API Key: {header}={key}", "CRITICAL")
                        return
                    time.sleep(0.05)
                except requests.RequestException:
                    pass
'''
    with open(os.path.join(exploits_dir, "auth_bruteforce.py"), 'w') as f:
        f.write(auth_brute_code)

    # 8.8 Create AI Engine
    ai_engine_code = r'''import os
import json
import google.genai as genai
from backend.database.db_manager import DBManager

class AIEngine:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
            self.model = 'gemini-2.0-flash'  # Updated model name
        self.db = DBManager()

    def analyze_logs(self):
        if not self.api_key:
            return {"summary": "AI Analysis Unavailable: Missing GEMINI_API_KEY", "score": 0}

        # Fetch recent logs
        conn = self.db.conn
        cursor = conn.execute("SELECT scan_type, target, result, severity FROM logs ORDER BY id DESC LIMIT 50")
        logs = cursor.fetchall()
        
        if not logs:
            return {"summary": "No data to analyze.", "score": 100}

        log_text = "\n".join([f"[{row[3]}] {row[0]} on {row[1]}: {row[2]}" for row in logs])
        
        prompt = f"""
        Act as a CISO. Analyze these security scan logs from ScanOps AI:
        {log_text}
        
        Provide a JSON response with:
        1. "summary": A brief executive summary.
        2. "score": A risk score (0-100, where 100 is safe).
        3. "fixes": A list of prioritized remediation steps.
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            return {"error": str(e)}

    def analyze_code(self, code_snippet, language="python"):
        if not self.api_key:
            return {"error": "Missing API Key"}

        prompt = f"""
        Analyze this {language} code snippet for security vulnerabilities.
        
        Code:
        ```{language}
        {code_snippet}
        ```
        
        Provide a JSON response with:
        1. "vulnerable": boolean
        2. "severity": "LOW", "MEDIUM", "HIGH", "CRITICAL" or "SAFE"
        3. "explanation": Technical explanation
        4. "fixed_code": The secure version of the code
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            return {"error": str(e)}

    def chat(self, message, history=[]):
        if not self.api_key:
            return {"response": "AI Unavailable"}

        # Construct context from history
        context = "\n".join([f"User: {h.get('user','')}\nAI: {h.get('ai','')}" for h in history[-5:]])
        prompt = f"You are ScanOps AI, an offensive security expert.\n\nContext:\n{context}\n\nUser: {message}\nAI:"
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            return {"response": response.text}
        except Exception as e:
            return {"error": str(e)}
'''
    with open(os.path.join(backend_dir, "ai_engine.py"), 'w') as f:
        f.write(ai_engine_code)

    # 9. Update API to handle Vectors
    api_code = r'''from flask import Flask, jsonify, request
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
from backend.ai_engine import AIEngine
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
CORS(app)

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-secret-change-me")
jwt = JWTManager(app)
bcrypt.init_app(app)
app.register_blueprint(auth_bp, url_prefix='/auth')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "vuln_logs.db")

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
        conn = get_db_connection()
        logs = conn.execute('SELECT * FROM logs ORDER BY id DESC').fetchall()
        conn.close()
        return jsonify([dict(row) for row in logs])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scan', methods=['POST'])
@jwt_required()
def run_scan():
    target = request.json.get('target')
    if not target: return jsonify({"error": "Target required"}), 400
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
'''
    with open(os.path.join(backend_dir, "api.py"), 'w') as f:
        f.write(api_code)

    print("✅ Backend fixed. Database, Rules, Analyzers, Auth, Scanners, Exploits, and API are now synchronized.")

if __name__ == "__main__":
    fix_backend_v2()