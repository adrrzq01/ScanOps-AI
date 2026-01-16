import os
import shutil

def fix_database():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define paths
    backend_dir = os.path.join(root_dir, "backend")
    database_dir = os.path.join(backend_dir, "database")
    init_file = os.path.join(database_dir, "__init__.py")
    target_db_manager = os.path.join(database_dir, "db_manager.py")
    
    # Possible wrong locations
    wrong_loc_1 = os.path.join(root_dir, "db_manager.py")
    wrong_loc_2 = os.path.join(backend_dir, "exploits", "db_manager.py")

    # 1. Create directory
    os.makedirs(database_dir, exist_ok=True)
    
    # 2. Create __init__.py
    if not os.path.exists(init_file):
        open(init_file, "w").close()
        
    # 3. Move or Create db_manager.py
    if os.path.exists(wrong_loc_1):
        print(f"Moving {wrong_loc_1} to {target_db_manager}")
        shutil.move(wrong_loc_1, target_db_manager)
    elif os.path.exists(wrong_loc_2):
        print(f"Moving {wrong_loc_2} to {target_db_manager}")
        shutil.move(wrong_loc_2, target_db_manager)
    elif not os.path.exists(target_db_manager):
        # Write fresh if missing
        print("Creating db_manager.py from scratch...")
        code = r'''import sqlite3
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
'''
        with open(target_db_manager, "w") as f:
            f.write(code)

    print("✅ Database module fixed. You can now run the attack.")

if __name__ == "__main__":
    fix_database()