import os

def create_structure():
    root = "."
    
    # List of directories to create
    dirs = [
        "backend/scanners",
        "backend/analyzers",
        "backend/exploits",
        "backend/database",
        "backend/utils",
        "backend/reports/scans",
        "frontend/src/components",
        "frontend/src/pages",
        "frontend/src/services",
        "wordlists"
    ]
    
    # List of empty files to create
    files = [
        "backend/main.py",
        "backend/config.py",
        "backend/permissions.py",
        "backend/scanners/__init__.py",
        "backend/scanners/port_scanner.py",
        "backend/scanners/os_detection.py",
        "backend/scanners/service_enum.py",
        "backend/analyzers/__init__.py",
        "backend/analyzers/repo_cloner.py",
        "backend/analyzers/secret_scanner.py",
        "backend/analyzers/vuln_patterns.py",
        "backend/analyzers/report_generator.py",
        "backend/exploits/__init__.py",
        "backend/exploits/sql_injection.py",
        "backend/exploits/xss_tester.py",
        "backend/exploits/dir_buster.py",
        "backend/exploits/auth_bruteforce.py",
        "backend/database/__init__.py",
        "backend/utils/__init__.py",
        "backend/utils/logger.py",
        "backend/utils/payloads.py",
        "backend/utils/validators.py",
        "frontend/package.json",
        "frontend/src/App.jsx",
        "wordlists/directories.txt",
        "wordlists/passwords.txt",
        "README.md",
        "LICENSE"
    ]

    print(f"Creating project structure...")

    for d in dirs:
        os.makedirs(os.path.join(root, d), exist_ok=True)

    for f in files:
        path = os.path.join(root, f)
        if not os.path.exists(path):
            with open(path, 'w') as file:
                pass 

    print("✅ Project structure created successfully!")

if __name__ == "__main__":
    create_structure()