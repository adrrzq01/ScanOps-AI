import os
import json
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class LicenseScanner:
    def scan_path(self, path):
        console.print(f"[bold blue]📜 Starting License Check...[/bold blue]")
        
        license_found = False
        for root, _, files in os.walk(path):
            for file in files:
                if file.lower() in ["license", "license.txt", "copying", "copying.txt"]:
                    license_found = True
                    db.log_vuln("License Check", file, "License file found", "INFO")
                
                if file == "package.json":
                    self._check_npm_license(os.path.join(root, file))

        if not license_found:
             db.log_vuln("License Check", "Project", "No LICENSE file found (Legal Risk)", "MEDIUM")

    def _check_npm_license(self, file_path):
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                license_type = data.get("license", "Unknown")
                db.log_vuln("License Check", "package.json", f"NPM License: {license_type}", "INFO")
        except:
            pass
