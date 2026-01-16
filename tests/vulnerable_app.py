"""
⚠️  SECURITY WARNING ⚠️

This file contains INTENTIONALLY VULNERABLE code for testing purposes only.
It demonstrates common web security vulnerabilities and should NEVER be deployed
to a production environment or exposed to the internet.

Vulnerabilities demonstrated:
- SQL Injection (line 21, 32)
- Cross-Site Scripting (XSS) (line 35)
- Error information disclosure (line 29)

Use only for educational purposes and security testing.
"""

from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)

# Vulnerable SQL Database Setup
conn = sqlite3.connect(':memory:', check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE users (id INTEGER, username TEXT, password TEXT)")
c.execute("INSERT INTO users VALUES (1, 'admin', 'secret123')")
conn.commit()

@app.route('/')
def home():
    return "<h1>Vulnerable App</h1><p>Endpoints: /login?username=... , /search?q=...</p>"

@app.route('/login')
def login():
    username = request.args.get('username', '')
    # VULNERABILITY: SQL Injection (Direct string concatenation)
    query = f"SELECT * FROM users WHERE username = '{username}'"
    try:
        c.execute(query)
        user = c.fetchone()
        if user:
            return f"Logged in as {user[1]}"
        return "Login failed"
    except Exception as e:
        return f"SQL Error: {e}" # VULNERABILITY: Error leaking

@app.route('/search')
def search():
    q = request.args.get('q', '')
    # VULNERABILITY: Reflected XSS (No escaping)
    return render_template_string(f"Search results for: {q}")

if __name__ == '__main__':
    app.run(port=5000)