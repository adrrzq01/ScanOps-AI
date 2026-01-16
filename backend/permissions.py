import uuid
from datetime import datetime

class PermissionManager:
    @staticmethod
    def log_approved_operation(op_type, target, user):
        op_id = str(uuid.uuid4())
        print(f"[AUDIT] Operation {op_id}: {op_type} on {target} approved by {user} at {datetime.now()}")
        return op_id
