import os
import shutil

def fix_audit():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define paths
    analyzers_dir = os.path.join(root_dir, "backend", "analyzers")
    init_file = os.path.join(analyzers_dir, "__init__.py")
    target_scanner = os.path.join(analyzers_dir, "secret_scanner.py")
    
    # Source file (likely in root based on previous steps)
    source_scanner = os.path.join(root_dir, "secret_scanner.py")

    # 1. Create directory
    os.makedirs(analyzers_dir, exist_ok=True)
    
    # 2. Create __init__.py
    if not os.path.exists(init_file):
        open(init_file, "w").close()
        
    # 3. Move or Create secret_scanner.py
    if os.path.exists(source_scanner):
        print(f"Moving {source_scanner} to {target_scanner}")
        shutil.move(source_scanner, target_scanner)
    elif not os.path.exists(target_scanner):
        # If not found in root, write it fresh (fallback)
        print("Creating secret_scanner.py from scratch...")
        code = r'''import os
import re
from rich.console import Console
from rich.table import Table

console = Console()

class SecretScanner:
    def __init__(self):
        # Regex patterns to detect secrets
        self.patterns = {
            "AWS Access Key": r"AKIA[0-9A-Z]{16}",
            "Private Key": r"-----BEGIN PRIVATE KEY-----",
            "Generic API Key": r"api_key\s*=\s*['\"][a-zA-Z0-9]{20,}['\"]",
            "Hardcoded Password": r"password\s*=\s*['\"][a-zA-Z0-9@#$%^&*]{6,}['\"]"
        }

    def scan_path(self, path):
        console.print(f"[bold blue]🔍 Starting Secret Scan on: {path}[/bold blue]")
        
        found_secrets = []

        if not os.path.exists(path):
            console.print(f"[bold red]❌ Path not found: {path}[/bold red]")
            return

        # Walk through all files in the directory
        for root, _, files in os.walk(path):
            for file in files:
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

        console.print(table)
'''
        with open(target_scanner, "w") as f:
            f.write(code)

    print("✅ Audit module fixed. You can now run the audit.")

if __name__ == "__main__":
    fix_audit()