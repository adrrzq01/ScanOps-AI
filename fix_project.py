import os

def fix_project():
    # Get the root directory (where this script is)
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Ensure backend package exists
    backend_dir = os.path.join(root_dir, "backend")
    os.makedirs(backend_dir, exist_ok=True)
        
    # 2. Ensure __init__.py exists in backend
    init_backend = os.path.join(backend_dir, "__init__.py")
    if not os.path.exists(init_backend):
        open(init_backend, "w").close()

    # 3. Ensure scanners package exists
    scanners_dir = os.path.join(backend_dir, "scanners")
    os.makedirs(scanners_dir, exist_ok=True)

    # 4. Ensure __init__.py exists in scanners
    init_scanners = os.path.join(scanners_dir, "__init__.py")
    if not os.path.exists(init_scanners):
        open(init_scanners, "w").close()

    # 5. Write the PortScanner code to the correct file
    scanner_path = os.path.join(scanners_dir, "port_scanner.py")
    code = """import nmap
from rich.console import Console
from rich.table import Table
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class PortScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()

    def scan(self, target, ports="1-1000"):
        console.print(f"[bold blue]🚀 Starting Enterprise Network Scan on {target}[/bold blue]")
        
        try:
            # 1. Ping Scan (Host Discovery)
            console.print("[yellow]📡 Performing Ping Scan...[/yellow]")
            self.nm.scan(target, arguments='-sn')
            if target not in self.nm.all_hosts():
                console.print(f"[bold red]❌ Host {target} seems down (Ping failed).[/bold red]")
                db.log_vuln("Network Scan", target, "Host unreachable", "INFO")
                return

            # 2. TCP Service & OS & Vuln Scan
            console.print("[yellow]🔍 Running TCP Service, OS, and Vulnerability Scan...[/yellow]")
            self.nm.scan(target, ports, arguments='-sV -O --script vuln')
            self._display_results(target, "TCP")
            
            # 3. UDP Scan (Top 20 ports)
            console.print("[yellow]🔍 Running UDP Scan (Top 20 Ports)...[/yellow]")
            try:
                self.nm.scan(target, arguments='-sU --top-ports 20')
                self._display_results(target, "UDP")
            except Exception as e:
                console.print(f"[red]UDP Scan Error (Root required?): {e}[/red]")

        except Exception as e:
            console.print(f"[bold red]❌ Error:[/bold red] {e}")

    def _display_results(self, target, protocol_type):
        if target not in self.nm.all_hosts():
            return

        if 'osmatch' in self.nm[target] and self.nm[target]['osmatch']:
            os_match = self.nm[target]['osmatch'][0]
            console.print(f"[bold cyan]🖥️  OS Detected ({protocol_type}):[/bold cyan] {os_match['name']} ({os_match['accuracy']}%)")
            db.log_vuln("OS Detection", target, f"{os_match['name']}", "INFO")

        for proto in self.nm[target].all_protocols():
            table = Table(title=f"{protocol_type} Protocol: {proto.upper()}")
            table.add_column("Port", style="cyan")
            table.add_column("State", style="green")
            table.add_column("Service", style="magenta")
            table.add_column("Version", style="yellow")

            lport = self.nm[target][proto].keys()
            for port in sorted(lport):
                service = self.nm[target][proto][port]
                full_version = f"{service.get('product', '')} {service.get('version', '')}".strip()
                table.add_row(
                    str(port),
                    service['state'],
                    service['name'],
                    full_version
                )
                db.log_vuln("Port Scan", target, f"Port {port}/{proto}: {service['name']} {full_version}", "INFO")
            console.print(table)
"""
    with open(scanner_path, "w") as f:
        f.write(code)

    print("✅ Project structure fixed. You can now run the scan.")

if __name__ == "__main__":
    fix_project()