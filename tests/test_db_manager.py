import pytest
from backend.database.db_manager import DBManager
from backend.database.connection_pool import DatabaseConnectionPool
import os
import tempfile


@pytest.fixture
def temp_db():
    """Create a temporary database for testing"""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    # Create a temporary connection pool
    temp_pool = DatabaseConnectionPool(path)

    # Create DBManager instance with temp pool
    db = DBManager()
    db.pool = temp_pool  # Override the pool for this instance
    db.create_table()

    yield db

    # Cleanup
    if os.path.exists(path):
        os.remove(path)


class TestDBManager:
    """Test database operations"""
    
    def test_create_table(self, temp_db):
        """Test table creation"""
        from backend.database.connection_pool import db_pool
        with db_pool.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='logs'")
            assert cursor.fetchone() is not None
    
    def test_log_vuln(self, temp_db):
        """Test logging vulnerabilities"""
        temp_db.log_vuln("SQL Injection", "http://target.com", "Found SQLi", "CRITICAL")

        with temp_db.pool.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT scan_type, target, result, severity FROM logs")
            row = cursor.fetchone()

            assert row is not None
            assert row[0] == "SQL Injection"
            assert row[1] == "http://target.com"
            assert row[2] == "Found SQLi"
            assert row[3] == "CRITICAL"
    
    def test_clear_logs(self, temp_db):
        """Test clearing logs"""
        from backend.database.connection_pool import db_pool

        # Clear any existing logs first
        temp_db.clear_logs()

        # Add test logs
        temp_db.log_vuln("Test", "http://test.com", "Test result", "INFO")
        temp_db.log_vuln("Test2", "http://test2.com", "Test result 2", "INFO")

        # Verify logs exist
        with temp_db.pool.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM logs")
            count_before = cursor.fetchone()[0]
            assert count_before == 2

        # Clear logs
        temp_db.clear_logs()

        # Verify logs are cleared
        with temp_db.pool.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM logs")
            count_after = cursor.fetchone()[0]
            assert count_after == 0
