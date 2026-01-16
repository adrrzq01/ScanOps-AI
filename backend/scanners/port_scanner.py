import nmap
from rich.console import Console
from rich.table import Table
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class PortScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()

    def scan(self, target, ports="1-1000"):
        console.print(f"[bold blue]🚀 Starting Scan on {target} (Ports: {ports})[/bold blue]")
        
        try:
            # -sV: Service Version Detection
            self.nm.scan(target, ports, arguments='-sV')
            
            if target not in self.nm.all_hosts():
                console.print(f"[bold red]❌ Host {target} seems down.[/bold red]")
                return

            # Display Results
            for proto in self.nm[target].all_protocols():
                table = Table(title=f"Protocol: {proto.upper()}")
                table.add_column("Port", style="cyan")
                table.add_column("State", style="green")
                table.add_column("Service", style="magenta")
                table.add_column("Version", style="yellow")

                lport = self.nm[target][proto].keys()
                for port in sorted(lport):
                    service = self.nm[target][proto][port]
                    table.add_row(
                        str(port),
                        service['state'],
                        service['name'],
                        f"{service['product']} {service['version']}"
                    )
                    db.log_vuln("Port Scan", target, f"Open Port: {port} ({service['name']})", "INFO")
                
                console.print(table)

        except Exception as e:
            console.print(f"[bold red]❌ Error:[/bold red] {e}")
