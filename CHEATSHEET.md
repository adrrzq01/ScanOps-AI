# ScanOps Ai Command Cheat Sheet

## 1. Setup & Environment

### Activate Virtual Environment
# ⚠️ Run this every time you open a new terminal!
source venv/bin/activate

### Install/Update Dependencies
# Run this if you change requirements.txt
pip install -r requirements.txt

---

## 2. Running ScanOps Ai Modes

### Mode 1: Network Recon (Port Scan)
# Scans for open ports on a target IP
python main.py --scan 127.0.0.1

### Mode 2: Code Audit (SAST)
# Scans a local directory for secrets and vulnerabilities
# "." means the current directory
python main.py --audit .

### Mode 3: Active Exploitation (DAST)
# Simulates SQLi, XSS, and Directory Busting (Requires Permission)
python main.py --attack "http://127.0.0.1:5000/login?username=admin"

---

## 3. Backend & Database

### Start API Server (For Frontend)
# Runs on http://127.0.0.1:5000
python backend/main.py

### Start Frontend Server
# Runs on http://127.0.0.1:5173 (dev) or 4173 (production)
cd frontend && npm run dev

### Generate PDF Report
# After scan completes, click "Generate PDF" button in the UI
# PDF will be generated with AI-analyzed results

---

## 4. Testing & Validation

### Run All Tests
# All 18 tests should pass
pytest tests/ -v

### Run Specific Test
pytest tests/test_validators.py -v

### Check Test Coverage
pytest tests/ --cov=backend

---

## 5. Production Deployment

### Start Backend (Production)
gunicorn -w 4 -b 127.0.0.1:5000 "backend.main:app"

### Build & Serve Frontend (Production)
cd frontend && npm run build && npm run preview

---

## 6. Troubleshooting

### ModuleNotFoundError
# Make sure conftest.py exists in tests/ directory
ls tests/conftest.py

### API Connection Error
# Verify backend is running on port 5000
lsof -i :5000

### PDF Generation Issues
# Ensure reportlab is installed
pip install reportlab