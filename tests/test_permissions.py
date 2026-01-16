import pytest
from backend.permissions import PermissionManager
import uuid


class TestPermissionManager:
    """Test permission management system"""

    def test_log_approved_operation(self):
        """Test logging approved operations"""
        op_id = PermissionManager.log_approved_operation("SQL Injection Test", "http://target.com", "admin")

        assert op_id is not None
        assert isinstance(op_id, str)
        # Should be a valid UUID string
        assert len(op_id) == 36  # UUID4 format length
        # Verify it's a valid UUID
        uuid.UUID(op_id)

    def test_log_approved_operation_with_none_user(self):
        """Test operation logging with None user (should handle gracefully)"""
        op_id = PermissionManager.log_approved_operation("XSS Test", "http://example.com", None)

        assert op_id is not None
        assert isinstance(op_id, str)
        # Should be a valid UUID string
        uuid.UUID(op_id)

    def test_log_approved_operation_return_type(self):
        """Test that operation logging returns a string UUID"""
        op_id = PermissionManager.log_approved_operation("Scan", "http://test.com", "user")

        assert isinstance(op_id, str)
        # Should be a valid UUID
        uuid.UUID(op_id)
