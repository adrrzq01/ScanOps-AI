import sqlite3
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
