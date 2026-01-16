import sqlite3
import threading
import os
from contextlib import contextmanager

class DatabaseConnectionPool:
    def __init__(self, db_path):
        self.db_path = db_path
        self.local = threading.local()

    @contextmanager
    def get_connection(self):
        if not hasattr(self.local, 'connection'):
            self.local.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.local.connection.row_factory = sqlite3.Row

        try:
            yield self.local.connection
        except Exception as e:
            # Rollback on error
            if self.local.connection:
                self.local.connection.rollback()
            raise e

    def close_all(self):
        if hasattr(self.local, 'connection'):
            self.local.connection.close()

# Global connection pool
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "vuln_logs.db")
db_pool = DatabaseConnectionPool(DB_PATH)