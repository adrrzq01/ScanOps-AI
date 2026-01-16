import re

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
