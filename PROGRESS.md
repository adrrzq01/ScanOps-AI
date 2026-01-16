# ScanOps Ai Project Progress Report

This document tracks the development journey of **ScanOps Ai**, detailing features implemented, tools used, challenges faced, and solutions applied.

---

## 🟢 Phase 1: Foundation & Setup
**Objective:** Create a robust project structure and manage dependencies.

- **Actions Taken:**
  - Created project root `VulnSight_Project`.
  - Established directory structure (`backend/`, `frontend/`, `scanners/`, `exploits/`).
  - Created `requirements.txt` for dependency management.
  - Implemented `setup_project.py` to automate folder creation.
  - Set up Python Virtual Environment (`venv`) to avoid system conflicts.

- **Issues & Solutions:**
  - ❌ *Issue:* `externally-managed-environment` error on Kali Linux.
  - ✅ *Solution:* Used `python3 -m venv venv` to isolate packages.

---

## 🔵 Phase 2: Network Recon (Mode 1)
**Objective:** Scan target IPs for open ports and service versions.

- **Tech Stack:** `python-nmap`, `rich` (for UI).
- **Actions Taken:**
  - Developed `backend/scanners/port_scanner.py`.
  - Integrated Nmap for port scanning and service detection (`-sV`).
  - Added `--scan` argument to `main.py`.

- **Issues & Solutions:**
  - ❌ *Issue:* `ModuleNotFoundError: No module named 'backend'`.
  - ✅ *Solution:* Added `__init__.py` files to all directories and fixed import paths using `fix_project.py`.

---

## 🟣 Phase 3: Code Audit (Mode 2)
**Objective:** Static Analysis (SAST) to find secrets in local files.

- **Tech Stack:** Python `re` (Regex).
- **Actions Taken:**
  - Developed `backend/analyzers/secret_scanner.py`.
  - Defined Regex patterns for AWS keys, Private Keys, and hardcoded passwords.
  - Added `--audit` argument to `main.py`.

- **Issues & Solutions:**
  - ❌ *Issue:* Scanner file was created in the root directory instead of `analyzers/`.
  - ✅ *Solution:* Created `fix_audit.py` to move the file and ensure correct package structure.

---

## 🔴 Phase 4: Active Exploitation (Mode 3)
**Objective:** Dynamic Analysis (DAST) to simulate attacks (SQLi, XSS, DirBusting).

- **Tech Stack:** `requests`, `urllib`.
- **Actions Taken:**
  - **Safety:** Implemented `backend/permissions.py` to require user confirmation.
  - **SQL Injection:** Created `sql_injection.py` for Error-Based and Boolean-Blind detection.
  - **XSS:** Created `xss_tester.py` for Reflected XSS detection.
  - **DirBuster:** Created `dir_buster.py` to find hidden paths like `/admin`.
  - **Target:** Built `vulnerable_app.py` (Flask) to safely test exploits.

- **Issues & Solutions:**
  - ❌ *Issue:* SQL Scanner missed generic "SQL Error" messages.
  - ✅ *Solution:* Updated signature list in `sql_injection.py`.
  - ❌ *Issue:* XSS Scanner appended payloads incorrectly (`&xss_test=`).
  - ✅ *Solution:* Refactored to parse URL and inject into *existing* parameters.
  - ❌ *Issue:* DirBuster appended paths to query strings.
  - ✅ *Solution:* Used `urlparse` to isolate the root domain before scanning.

---

## 🟠 Phase 5: Database & API
**Objective:** Persist scan data and serve it to a Frontend.

- **Tech Stack:** `sqlite3`, `flask`, `flask-cors`.
- **Actions Taken:**
  - Developed `backend/database/db_manager.py` for SQLite operations.
  - Integrated logging into all exploit modules.
  - Created `backend/api.py` to serve logs as JSON.
  - Added `--serve` and `--clear-db` commands.

- **Issues & Solutions:**
  - ❌ *Issue:* Database module import errors.
  - ✅ *Solution:* Created `fix_database.py` to organize the database module.

---

## 🔐 Phase 6: Authentication & Frontend
**Objective:** Secure the tool and build a modern React GUI.

- **Tech Stack:** `flask-jwt-extended`, `flask-bcrypt`, `React`, `Vite`, `axios`.
- **Actions Taken:**
  - **Backend Auth:** Created `backend/auth.py` handling JWT tokens and Bcrypt hashing.
  - **Frontend Setup:** Initialized Vite React app with a dark "Hacker" theme.
  - **State Management:** Built `AuthContext.jsx` to manage user sessions globally.
  - **Security:** Implemented `ProtectedRoute.jsx` to redirect unauthenticated users.
  - **UI:** Built `Login.jsx` and `Dashboard.jsx`.

- **Issues & Solutions:**
  - ❌ *Issue:* `ModuleNotFoundError` for `backend.auth`.
  - ✅ *Solution:* Created `fix_auth.py` to generate the missing module.
  - ❌ *Issue:* Vite import errors due to flat file structure.
  - ✅ *Solution:* Created `fix_frontend_structure.py` to organize components into `pages/` and `context/`.

---

## 🚀 Phase 7: Full Integration & Polish
**Objective:** Connect the UI to the Backend and ensure usability.

- **Actions Taken:**
  - **API Expansion:** Added `POST` endpoints for `/api/scan`, `/api/audit`, and `/api/attack`.
  - **Logging:** Updated `port_scanner.py` and `secret_scanner.py` to write results to the DB.
  - **Control Panel:** Added input fields and "Execute" buttons to the Dashboard.
  - **Safety:** Added a confirmation popup for Mode 3 (Attacks) in the UI.
  - **Maintenance:** Added a "Clear Logs" button to the Dashboard.