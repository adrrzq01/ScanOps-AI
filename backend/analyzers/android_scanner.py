import os
import subprocess
import shutil
import xml.etree.ElementTree as ET
from rich.console import Console
from backend.database.db_manager import DBManager

console = Console()
db = DBManager()

class AndroidScanner:
    def scan_path(self, path):
        # 1. Look for APKs and decompile
        for root, _, files in os.walk(path):
            for file in files:
                if file.endswith(".apk"):
                    self._decompile_apk(os.path.join(root, file))

        # 2. Analyze Manifests and Source Code
        for root, _, files in os.walk(path):
            if "AndroidManifest.xml" in files:
                self._analyze_manifest(os.path.join(root, "AndroidManifest.xml"))
            
            for file in files:
                if file.endswith((".java", ".kt")):
                    self._analyze_code(os.path.join(root, file))

    def _decompile_apk(self, apk_path):
        console.print(f"[bold blue]📦 Found APK: {apk_path}. Attempting decompilation...[/bold blue]")
        output_dir = apk_path + "_decompiled"
        
        if os.path.exists(output_dir):
            return # Already decompiled
            
        # Try JADX (Must be installed on system)
        try:
            # -d: output directory
            subprocess.check_call(["jadx", "-d", output_dir, apk_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            console.print(f"[green]✅ Decompiled to {output_dir}[/green]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "Decompilation successful", "INFO")
        except FileNotFoundError:
            console.print("[yellow]⚠️  JADX not found. Install JADX to enable APK analysis.[/yellow]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "JADX tool not found", "INFO")
        except subprocess.CalledProcessError:
            console.print("[red]❌ Decompilation failed.[/red]")
            db.log_vuln("APK Decompiler", os.path.basename(apk_path), "Decompilation failed", "LOW")

    def _analyze_manifest(self, file_path):
        console.print(f"[bold blue]🤖 Analyzing Android Manifest: {file_path}[/bold blue]")
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            ns = {'android': 'http://schemas.android.com/apk/res/android'}
            
            # Check for debuggable app
            app_elem = root.find("application")
            if app_elem is not None:
                debuggable = app_elem.get(f"{{{ns['android']}}}debuggable")
                if debuggable == "true":
                    db.log_vuln("Android Audit", "AndroidManifest.xml", "App is debuggable (RCE Risk)", "CRITICAL")

            dangerous_perms = ["android.permission.SEND_SMS", "android.permission.READ_CONTACTS", 
                               "android.permission.ACCESS_FINE_LOCATION", "android.permission.RECORD_AUDIO"]
            for perm in root.findall("uses-permission"):
                name = perm.get(f"{{{ns['android']}}}name")
                if name in dangerous_perms:
                    db.log_vuln("Android Audit", "AndroidManifest.xml", f"Dangerous: {name}", "MEDIUM")
        except Exception:
            pass

    def _analyze_code(self, file_path):
        try:
            with open(file_path, 'r', errors='ignore') as f:
                content = f.read()
            if "setJavaScriptEnabled(true)" in content:
                db.log_vuln("Android Code", os.path.basename(file_path), "Insecure WebView (JS Enabled)", "HIGH")
            if "MODE_WORLD_READABLE" in content:
                db.log_vuln("Android Code", os.path.basename(file_path), "Insecure File Mode (World Readable)", "HIGH")
        except:
            pass
