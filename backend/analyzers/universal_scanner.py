import os
import json
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class UniversalScanner:
    def __init__(self):
        self.rules = []
        self.load_rules()

    def load_rules(self):
        """Loads all JSON rule files from backend/rules/"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        rules_dir = os.path.join(base_dir, "rules")
        
        if not os.path.exists(rules_dir):
            os.makedirs(rules_dir)
            return

        for filename in os.listdir(rules_dir):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(rules_dir, filename), 'r') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            self.rules.extend(data)
                except Exception as e:
                    console.print(f"[red]Failed to load rule {filename}: {e}[/red]")

    def scan_path(self, path):
        console.print(f"[bold blue]🔍 Starting Universal SAST Scan on: {path}[/bold blue]")
        
        if not os.path.exists(path):
            console.print(f"[bold red]❌ Path not found: {path}[/bold red]")
            return

        for root, _, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                self._scan_file(file_path)

    def _scan_file(self, file_path):
        _, ext = os.path.splitext(file_path)
        
        # Filter rules that apply to this file extension (or "*")
        applicable_rules = [
            r for r in self.rules 
            if "*" in r['languages'] or ext in r['languages']
        ]

        if not applicable_rules:
            return

        try:
            with open(file_path, "r", errors="ignore") as f:
                lines = f.readlines()
                
            for i, line in enumerate(lines):
                for rule in applicable_rules:
                    for pattern in rule['patterns']:
                        if re.search(pattern, line):
                            self._report_finding(file_path, i + 1, line.strip(), rule)
        except Exception:
            pass

    def _report_finding(self, file_path, line_num, code_snippet, rule):
        filename = os.path.basename(file_path)
        msg = f"[{rule['id']}] {rule['description']}"
        
        console.print(f"[bold red]Found {rule['id']}[/bold red] in {filename}:{line_num}")
        console.print(f"   └── Snippet: [yellow]{code_snippet[:50]}...[/yellow]")
        console.print(f"   └── Fix: [green]{rule['remediation']}[/green]")
        
        db.log_vuln("SAST", f"{filename}:{line_num}", msg, rule['severity'])
