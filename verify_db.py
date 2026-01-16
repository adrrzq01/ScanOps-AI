import sqlite3
import os
from rich.console import Console
from rich.table import Table

console = Console()
db_path = os.path.join("backend", "database", "vuln_logs.db")

if not os.path.exists(db_path):
    console.print("[red]❌ Database not found. Run an attack first![/red]")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT scan_type, target, result, severity FROM logs")
    rows = cursor.fetchall()

    table = Table(title="📊 Database Logs")
    table.add_column("Type", style="cyan"); table.add_column("Target", style="blue"); table.add_column("Result", style="green"); table.add_column("Severity", style="red")
    for row in rows: table.add_row(*row)
    console.print(table)