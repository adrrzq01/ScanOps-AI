import logging
import os
from datetime import datetime

class SecurityLogger:
    def __init__(self):
        self.logger = logging.getLogger('security')
        self.logger.setLevel(logging.INFO)

        # Create logs directory if it doesn't exist
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
        os.makedirs(log_dir, exist_ok=True)

        # File handler for security events
        log_file = os.path.join(log_dir, f'security_{datetime.now().strftime("%Y%m%d")}.log')
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s - IP:%(ip)s - User:%(user)s'
        )
        file_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)

    def log_security_event(self, event_type, details, ip='unknown', user='unknown'):
        self.logger.info(f'{event_type}: {details}', extra={
            'ip': ip,
            'user': user
        })

    def log_attack_attempt(self, attack_type, target, ip='unknown', user='unknown'):
        self.logger.warning(f'ATTACK_ATTEMPT - {attack_type} on {target}', extra={
            'ip': ip,
            'user': user
        })

# Global security logger
security_logger = SecurityLogger()