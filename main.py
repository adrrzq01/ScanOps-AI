import sys
import os
import argparse

# Ensure we can import from our own backend folders
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import requests
    import nmap
    import git
    from rich.console import Console
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

console = Console()

def main():
    console.print("[bold red]⚔️  ScanOps AI Enterprise Loaded - AGGRESSIVE MODE[/bold red]")
    
    parser = argparse.ArgumentParser(description="ScanOps AI - Offensive Security Suite")
    parser.add_argument("--scan", help="Target IP to scan (Mode 1)", type=str)
    parser.add_argument("--audit", help="Local path to scan for secrets (Mode 2)", type=str)
    parser.add_argument("--attack", help="Target URL for Active Exploitation (Mode 3)", type=str)
    parser.add_argument("--serve", help="Start the Backend API Server for Frontend", action="store_true")
    parser.add_argument("--clear-db", help="Clear all scan logs from database", action="store_true")
    args = parser.parse_args()

    if args.scan:
        try:
            from backend.scanners.port_scanner import PortScanner
            scanner = PortScanner()
            scanner.scan(args.scan)
        except ImportError as e:
            console.print(f"[red]Could not import PortScanner: {e}[/red]")
    elif args.audit:
        try:
            from backend.analyzers.universal_scanner import UniversalScanner
            from backend.analyzers.dependency_scanner import DependencyScanner
            scanner = UniversalScanner()
            scanner.scan_path(args.audit)
            DependencyScanner().scan_path(args.audit)
        except ImportError as e:
            console.print(f"[red]Could not import Analyzers: {e}[/red]")
    elif args.attack:
        try:
            # NO PERMISSION CHECK - AGGRESSIVE MODE
            # 1. SQL Injection
            from backend.exploits.sql_injection import SQLInjector
            SQLInjector().scan(args.attack)
            
            # 2. XSS
            from backend.exploits.xss_tester import XSSTester
            XSSTester().scan(args.attack)
            
            # 3. Directory Buster
            from backend.exploits.dir_buster import DirBuster
            DirBuster().scan(args.attack)
        except ImportError as e:
            console.print(f"[red]Could not import Exploits: {e}[/red]")
    elif args.serve:
        try:
            from backend.api import run_api
            run_api()
        except ImportError as e:
            console.print(f"[red]Could not import API: {e}[/red]")
            console.print("Try running: pip install flask flask-cors")
    elif args.clear_db:
        from backend.database.db_manager import DBManager
        DBManager().clear_logs()
        console.print("[bold green]🗑️  Database logs cleared successfully![/bold green]")
    else:
        console.print("[yellow]Usage: python main.py --scan <IP> | --audit <PATH> | --attack <URL> | --serve | --clear-db[/yellow]")

if __name__ == "__main__":
    main()