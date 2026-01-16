import os
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class DependencyScanner:
    def __init__(self):
        self.known_bad = {
            "python": {
                "requests": {"max_safe": "2.31.0", "cve": "CVE-2023-32681"},
                "flask": {"max_safe": "2.0.0", "cve": "CVE-2023-XXXX"}
            }
        }

    def scan_path(self, path):
        console.print(f"[bold blue]📦 Starting Dependency Scan (SCA)...[/bold blue]")
        for root, _, files in os.walk(path):
            if "requirements.txt" in files:
                self._scan_python_reqs(os.path.join(root, "requirements.txt"))

    def _scan_python_reqs(self, file_path):
        try:
            with open(file_path, "r") as f:
                for line in f:
                    match = re.match(r"^([a-zA-Z0-9\-_]+)[=><]+([0-9\.]+)", line.strip())
                    if match:
                        pkg, ver = match.groups()
                        self._check_version("python", pkg, ver, file_path)
        except Exception:
            pass

    def _check_version(self, ecosystem, pkg, ver, file_path):
        vuln_info = self.known_bad.get(ecosystem, {}).get(pkg)
        if vuln_info and ver < vuln_info['max_safe']:
            msg = f"{pkg} {ver} < {vuln_info['max_safe']} ({vuln_info['cve']})"
            console.print(f"[bold red]🚨 {msg}[/bold red]")
            db.log_vuln("SCA", os.path.basename(file_path), msg, "HIGH")
