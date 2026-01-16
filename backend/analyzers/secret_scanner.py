import os
import re
from rich.console import Console
from rich.table import Table
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class SecretScanner:
    def __init__(self):
        # Regex patterns to detect secrets
        self.patterns = {
            "AWS Access Key": r"AKIA[0-9A-Z]{16}",
            "Private Key": r"-----BEGIN PRIVATE KEY-----",
            "Generic API Key": r"api_key\s*=\s*['\"][a-zA-Z0-9]{20,}['\"]",
            "Hardcoded Password": r"password\s*=\s*['\"][a-zA-Z0-9@#$%^&*]{6,}['\"]",
            # New Dangerous Functions
            "Dangerous Eval": r"eval\(",
            "Dangerous Exec": r"exec\(",
            "Insecure Pickle": r"pickle\.load\(",
            "OS Command Injection": r"os\.system\("
        }

    def scan_path(self, path):
        console.print(f"[bold blue]🔍 Starting Secret Scan on: {path}[/bold blue]")
        
        found_secrets = []

        if not os.path.exists(path):
            console.print(f"[bold red]❌ Path not found: {path}[/bold red]")
            return

        # Walk through all files in the directory
        for root, _, files in os.walk(path):
            # Check for Misconfigurations (Sensitive Files)
            for file in files:
                if file in [".env", "docker-compose.yml", "id_rsa", ".git"]:
                    console.print(f"[bold red]🚨 Misconfiguration Found:[/bold red] {file} exposed!")
                    db.log_vuln("Config Audit", file, "Sensitive file exposed", "HIGH")

                # Only scan text-based files
                if file.endswith(('.py', '.js', '.json', '.txt', '.md', '.env', '.yml')):
                    file_path = os.path.join(root, file)
                    self._scan_file(file_path, found_secrets)

        self._print_results(found_secrets)

    def _scan_file(self, file_path, results):
        try:
            with open(file_path, "r", errors="ignore") as f:
                content = f.read()
                for name, pattern in self.patterns.items():
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    for match in matches:
                        results.append({
                            "file": file_path,
                            "type": name,
                            "match": match[:30] + "..." # Truncate for display
                        })
        except Exception:
            pass

    def _print_results(self, secrets):
        if not secrets:
            console.print("[green]✅ No secrets found. Code looks clean![/green]")
            return

        table = Table(title="⚠️  Potential Secrets Found")
        table.add_column("File", style="cyan")
        table.add_column("Type", style="red")
        table.add_column("Snippet", style="yellow")

        for s in secrets:
            table.add_row(os.path.basename(s['file']), s['type'], s['match'])
            db.log_vuln("Secret Audit", s['file'], f"{s['type']} found", "HIGH")

        console.print(table)