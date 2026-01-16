# 🔒 ScanOps Ai - Advanced Security Vulnerability Scanner

**ScanOps Ai** is a comprehensive, intelligent security vulnerability scanner with three operational modes and AI-powered analysis. It combines network reconnaissance, code auditing, and active exploitation testing with machine learning-driven insights.

## ✨ Features

### 🎯 Three Scanning Modes

**Mode 1: Network Reconnaissance**
- Nmap-based port scanning
- Service enumeration
- Network vulnerability detection
- Input validation on all IP addresses
- Real-time logging and results tracking

**Mode 2: Code Audit (SAST)**
- GitHub repository integration
- Dependency scanning with CVE detection
- Secret detection in source code
- Vulnerability pattern matching
- 15+ real CVE database
- Automatic report generation

**Mode 3: Active Exploitation (DAST)**
- SQL Injection detection and testing
- Cross-Site Scripting (XSS) vulnerability testing
- Directory enumeration and bruting
- Permission-gated exploitation (requires explicit confirmation)
- Detailed vulnerability logging

### 🤖 AI-Powered Analysis

- Automatic risk assessment of vulnerabilities
- AI-generated CISO reports
- Severity classification and prioritization
- Smart remediation recommendations
- Natural language analysis

### 📄 PDF Report Generation

- Professional report generation from scan results
- AI analysis summary included
- Vulnerability breakdown by severity
- Actionable recommendations
- Timestamp and metadata tracking
- One-click PDF export

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Node.js 18+
- SQLite3
- Nmap (for network scanning)

### Installation

```bash
# Clone/Setup Project
cd ScanOps_Ai
source venv/bin/activate

# Configure Environment
cp .env.example .env
# Edit .env with your values

# Install Dependencies
pip install -r requirements.txt
cd frontend && npm install && cd ..

# Run Tests
pytest tests/ -v  # Should show 18/18 passing
```

### Running the Application

```bash
# Terminal 1 - Start Backend API
python backend/main.py
# Runs on http://localhost:5000

# Terminal 2 - Start Frontend
cd frontend && npm run dev
# Runs on http://localhost:5173
```

Access the application at `http://localhost:5173` and login with your credentials.

## 📖 Documentation

- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Quick overview of all features
- **[FINAL_STATUS_REPORT.md](FINAL_STATUS_REPORT.md)** - Complete technical documentation
- **[PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md)** - Pre-deployment security checklist
- **[CHEATSHEET.md](CHEATSHEET.md)** - Command reference guide
- **[INDEX.md](INDEX.md)** - Complete documentation index

## 🔑 Key Technologies

**Backend**
- Flask 3.1.2 (REST API)
- Python 3.13.9
- SQLite3 (database)
- google-genai (AI analysis)
- Flask-JWT-Extended (authentication)
- Bcrypt (password hashing)

**Frontend**
- React 18.2.0
- Vite 5.0.0 (build tool)
- React Router v6.20.0
- Axios 1.6.0 (HTTP client)
- jsPDF (PDF generation)

**Security**
- Input validation on all endpoints
- Permission system for sensitive operations
- Error boundaries and crash prevention
- Secrets management via environment variables
- Production-safe defaults

## 🔐 Security Features

### Input Validation
- IPv4 address validation
- HTTPS-only URL enforcement
- Path traversal prevention
- Directory traversal blocking
- GitHub URL validation
- Length and format validation

### Permission System
- Mode 3 (Active Exploitation) requires explicit user confirmation
- Operation logging with user tracking
- Permission confirmation modal in UI
- API-level enforcement

### Error Handling
- React ErrorBoundary for component crashes
- Graceful error recovery
- User-friendly error messages
- Detailed logs for debugging

### Secrets Management
- No hardcoded credentials
- Environment-based configuration
- .env template for deployment
- Secure API key management

## 📊 Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=term-missing

# Run specific test
pytest tests/test_validators.py -v
```

**Test Coverage**
- 18 automated tests (100% passing)
- Input validators: 94% coverage
- Permission system: 80% coverage
- Database operations: 100% coverage

## 📄 Generating PDF Reports

1. Run a security scan (any mode)
2. Click the **"📄 Generate PDF Report"** button in the sidebar
3. The PDF will be automatically downloaded to your system

The PDF report includes:
- Scan metadata and date
- Target information
- Vulnerability summary table
- AI-generated analysis
- Professional recommendations
- Severity breakdown

## 🛠️ Configuration

### Environment Variables (.env)

```
# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False

# Security
JWT_SECRET_KEY=your-secure-key-here

# AI/ML
GEMINI_API_KEY=your-gemini-api-key

# Database
DATABASE_URL=sqlite:///vuln_logs.db
```

### Production Deployment

```bash
# Install production dependencies
pip install gunicorn

# Start backend with Gunicorn
gunicorn -w 4 -b 127.0.0.1:5000 "backend.main:app"

# Build frontend
cd frontend && npm run build

# Serve frontend
npm run preview
```

## 📋 Pre-Deployment Checklist

- [ ] JWT_SECRET_KEY is secure and unique
- [ ] GEMINI_API_KEY is set to actual key
- [ ] FLASK_DEBUG is False
- [ ] All tests pass (18/18)
- [ ] .env file is in .gitignore
- [ ] Database has secure permissions
- [ ] Running behind HTTPS/TLS
- [ ] Rate limiting is configured
- [ ] Monitoring and logging configured

## 🎯 Use Cases

**Penetration Testing**
- Comprehensive vulnerability identification
- Active exploitation testing with permission controls
- Detailed reporting for clients

**Security Auditing**
- Code vulnerability scanning
- Dependency analysis
- AI-powered risk assessment

**DevSecOps Integration**
- CI/CD pipeline integration
- Automated security testing
- Scheduled scanning
- PDF report generation

**Security Training**
- Learn security concepts
- Understand vulnerability types
- Practice secure coding
- Review AI recommendations

## 🐛 Troubleshooting

### ModuleNotFoundError
```bash
# Ensure conftest.py exists
ls tests/conftest.py
```

### Backend Connection Issues
```bash
# Check if backend is running
lsof -i :5000

# Verify API endpoint
curl http://localhost:5000/api/status
```

### PDF Generation Fails
```bash
# Install jsPDF dependencies
cd frontend && npm install jspdf jspdf-autotable
```

### Tests Fail
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt
cd frontend && npm install

# Run with verbose output
pytest tests/ -v -s
```

## 📞 Support

For issues, questions, or suggestions:
1. Check the [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md) for common issues
2. Review documentation in [INDEX.md](INDEX.md)
3. Check test output: `pytest tests/ -v`
4. Review backend logs for API errors

## 📈 Performance

- Network scanning: <30 seconds for typical port range
- Code audit: <2 minutes for average repository
- AI analysis: <10 seconds per scan
- PDF generation: <5 seconds

## 🔄 Updates & Maintenance

- Regular dependency updates recommended
- CVE database updates included in dependency_scanner.py
- Security patches applied promptly
- Test suite ensures backward compatibility

## 📄 License

This project is provided as-is for security testing and educational purposes.

## 🎓 Learning Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/2.3.x/security/)
- [React Security](https://snyk.io/blog/10-react-security-best-practices/)

---

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: January 12, 2026  

**ScanOps Ai - Making Security Simple and Intelligent** 🚀
