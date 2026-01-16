import os
import re
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class ComplexityScanner:
    def scan_path(self, path):
        console.print(f"[bold blue]🧠 Starting Complexity Analysis...[/bold blue]")
        for root, _, files in os.walk(path):
            for file in files:
                if file.endswith(".py"):
                    self._analyze_python(os.path.join(root, file))
                elif file.endswith(".js") or file.endswith(".jsx"):
                    self._analyze_js(os.path.join(root, file))

    def _analyze_python(self, file_path):
        try:
            with open(file_path, "r", errors="ignore") as f:
                content = f.read()
            
            # Simple Cyclomatic Complexity: 1 + count(branching logic)
            branches = len(re.findall(r"\b(if|elif|for|while|except|with)\b", content))
            complexity = 1 + branches
            
            if complexity > 15:
                msg = f"High Cyclomatic Complexity: {complexity} (Hard to maintain)"
                db.log_vuln("Code Quality", os.path.basename(file_path), msg, "LOW")
        except:
            pass

    def _analyze_js(self, file_path):
        pass
