import os
import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import git
import tempfile
import shutil
from urllib.parse import urlparse

class MultiLanguageScanner:
    def __init__(self):
        self.language_patterns = self._initialize_patterns()
        self.supported_extensions = self._get_supported_extensions()

    def _initialize_patterns(self) -> Dict[str, Dict[str, List[Tuple[str, str, str]]]]:
        """Initialize vulnerability patterns for 25+ languages"""
        return {
            # Web Languages
            'javascript': {
                'extensions': ['.js', '.mjs', '.cjs'],
                'patterns': [
                    (r'eval\s*\(', 'HIGH', 'Code Injection', 'Use of eval() can execute arbitrary code'),
                    (r'document\.write\s*\(', 'HIGH', 'XSS Vulnerability', 'Direct DOM manipulation can lead to XSS'),
                    (r'innerHTML\s*=.*\+', 'MEDIUM', 'XSS Vulnerability', 'String concatenation in innerHTML'),
                    (r'localStorage\.setItem.*password|sessionStorage.*password', 'MEDIUM', 'Sensitive Data Storage', 'Storing passwords in browser storage'),
                    (r'console\.log.*password|console\.log.*token', 'LOW', 'Information Disclosure', 'Logging sensitive data to console'),
                ]
            },
            'typescript': {
                'extensions': ['.ts', '.tsx'],
                'patterns': [
                    (r'eval\s*\(', 'HIGH', 'Code Injection', 'Use of eval() can execute arbitrary code'),
                    (r'document\.write\s*\(', 'HIGH', 'XSS Vulnerability', 'Direct DOM manipulation can lead to XSS'),
                    (r'innerHTML\s*=.*\+', 'MEDIUM', 'XSS Vulnerability', 'String concatenation in innerHTML'),
                    (r'localStorage\.|sessionStorage\.', 'LOW', 'Data Storage', 'Browser storage usage detected'),
                    (r'any\s*:\s*any', 'LOW', 'Type Safety', 'TypeScript any type usage reduces type safety'),
                ]
            },
            'python': {
                'extensions': ['.py', '.pyw'],
                'patterns': [
                    (r'eval\s*\(', 'CRITICAL', 'Code Injection', 'Use of eval() can execute arbitrary code'),
                    (r'exec\s*\(', 'CRITICAL', 'Code Injection', 'Use of exec() can execute arbitrary code'),
                    (r'subprocess\.(call|Popen|run)\s*\(\s*.*shell\s*=\s*True', 'HIGH', 'Command Injection', 'Shell execution with user input'),
                    (r'pickle\.loads?\s*\(', 'HIGH', 'Deserialization Vulnerability', 'Pickle deserialization can lead to code execution'),
                    (r'os\.system\s*\(', 'MEDIUM', 'Command Injection', 'Direct system command execution'),
                    (r'requests\.get\s*\(\s*.*verify\s*=\s*False', 'MEDIUM', 'SSL/TLS Verification Disabled', 'HTTPS requests without certificate verification'),
                    (r'password\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded password'),
                    (r'secret|token|key\s*=\s*[\'"][^\'"]*[\'"]', 'LOW', 'Hardcoded Secrets', 'Potential hardcoded secret or token'),
                ]
            },
            'php': {
                'extensions': ['.php', '.phtml'],
                'patterns': [
                    (r'eval\s*\(', 'CRITICAL', 'Code Injection', 'Use of eval() can execute arbitrary PHP code'),
                    (r'\$\w+\s*=\s*\$_GET|\$_POST|\$_REQUEST', 'HIGH', 'SQL Injection/XSS', 'Direct user input assignment without sanitization'),
                    (r'mysql_query\s*\(', 'HIGH', 'SQL Injection', 'Deprecated mysql_query() function usage'),
                    (r'include\s*\(\s*\$\w+', 'MEDIUM', 'File Inclusion', 'Dynamic file inclusion can lead to LFI/RFI'),
                    (r'system\s*\(|exec\s*\(|shell_exec\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                    (r'md5\s*\(', 'LOW', 'Weak Cryptography', 'MD5 is cryptographically broken'),
                ]
            },
            'ruby': {
                'extensions': ['.rb', '.erb'],
                'patterns': [
                    (r'eval\s*\(', 'CRITICAL', 'Code Injection', 'Use of eval() can execute arbitrary Ruby code'),
                    (r'system\s*\(|exec\s*\(|`\s*.*\$\w+', 'HIGH', 'Command Injection', 'System command execution with user input'),
                    (r'ActiveRecord.*where.*\+', 'MEDIUM', 'SQL Injection', 'String concatenation in ActiveRecord queries'),
                    (r'render.*params|render.*session', 'MEDIUM', 'Mass Assignment', 'Rendering user-controlled parameters'),
                ]
            },
            'java': {
                'extensions': ['.java'],
                'patterns': [
                    (r'Runtime\.getRuntime\(\)\.exec\s*\(', 'HIGH', 'Command Injection', 'Runtime command execution'),
                    (r'Statement\.executeQuery\s*\(\s*.*\+', 'HIGH', 'SQL Injection', 'String concatenation in SQL queries'),
                    (r'PreparedStatement', 'LOW', 'SQL Best Practice', 'Consider using PreparedStatement for parameterized queries'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'csharp': {
                'extensions': ['.cs'],
                'patterns': [
                    (r'SqlCommand\s*\(\s*.*\+', 'HIGH', 'SQL Injection', 'String concatenation in SQL commands'),
                    (r'Process\.Start\s*\(', 'MEDIUM', 'Command Injection', 'Process execution without validation'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'cpp': {
                'extensions': ['.cpp', '.cc', '.cxx', '.c++'],
                'patterns': [
                    (r'gets\s*\(', 'CRITICAL', 'Buffer Overflow', 'Use of unsafe gets() function'),
                    (r'strcpy\s*\(', 'HIGH', 'Buffer Overflow', 'Use of unsafe strcpy() function'),
                    (r'sprintf\s*\(', 'MEDIUM', 'Buffer Overflow', 'Potential buffer overflow with sprintf'),
                    (r'system\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                ]
            },
            'c': {
                'extensions': ['.c', '.h'],
                'patterns': [
                    (r'gets\s*\(', 'CRITICAL', 'Buffer Overflow', 'Use of unsafe gets() function'),
                    (r'strcpy\s*\(', 'HIGH', 'Buffer Overflow', 'Use of unsafe strcpy() function'),
                    (r'sprintf\s*\(', 'MEDIUM', 'Buffer Overflow', 'Potential buffer overflow with sprintf'),
                    (r'system\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                    (r'printf\s*\(\s*.*\%s.*\%s', 'LOW', 'Format String', 'Potential format string vulnerability'),
                ]
            },
            'go': {
                'extensions': ['.go'],
                'patterns': [
                    (r'exec\.Command\s*\(', 'MEDIUM', 'Command Injection', 'Command execution without input validation'),
                    (r'sql\.Query\s*\(\s*.*\+', 'HIGH', 'SQL Injection', 'String concatenation in SQL queries'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'rust': {
                'extensions': ['.rs'],
                'patterns': [
                    (r'unsafe\s*\{', 'LOW', 'Unsafe Code', 'Use of unsafe Rust code blocks'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'swift': {
                'extensions': ['.swift'],
                'patterns': [
                    (r'NSUserDefaults\.standardUserDefaults', 'LOW', 'Data Storage', 'iOS data storage usage'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'kotlin': {
                'extensions': ['.kt', '.kts'],
                'patterns': [
                    (r'Runtime\.getRuntime\(\)\.exec\s*\(', 'HIGH', 'Command Injection', 'Runtime command execution'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'bash': {
                'extensions': ['.sh', '.bash'],
                'patterns': [
                    (r'eval\s+', 'CRITICAL', 'Code Injection', 'Use of eval in shell scripts'),
                    (r'\$\(\s*\$\w+', 'HIGH', 'Command Injection', 'Command substitution with variables'),
                    (r'curl.*\|\s*bash', 'HIGH', 'Remote Code Execution', 'Piping curl output to bash'),
                ]
            },
            'powershell': {
                'extensions': ['.ps1', '.psm1'],
                'patterns': [
                    (r'Invoke-Expression\s+', 'CRITICAL', 'Code Injection', 'Use of Invoke-Expression'),
                    (r'Invoke-WebRequest.*\|\s*Invoke-Expression', 'HIGH', 'Remote Code Execution', 'Downloading and executing remote code'),
                ]
            },
            'sql': {
                'extensions': ['.sql'],
                'patterns': [
                    (r'SELECT\s+.*FROM\s+.*WHERE\s+.*=\s*[\'"]\s*\+\s*\w+', 'HIGH', 'SQL Injection', 'String concatenation in SQL queries'),
                    (r'password|secret|key', 'MEDIUM', 'Sensitive Data', 'Potential storage of sensitive data'),
                ]
            },
            'yaml': {
                'extensions': ['.yml', '.yaml'],
                'patterns': [
                    (r'password|secret|key\s*:\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Credentials in configuration files'),
                ]
            },
            'dockerfile': {
                'extensions': ['Dockerfile', '.dockerfile'],
                'patterns': [
                    (r'FROM\s+.*:latest', 'LOW', 'Best Practice', 'Using latest tag can introduce unpredictability'),
                    (r'USER\s+root', 'MEDIUM', 'Security', 'Running as root user'),
                    (r'RUN\s+.*apt-get.*update.*\&\&.*install', 'LOW', 'Best Practice', 'Consider using multi-stage builds'),
                ]
            },
            'html': {
                'extensions': ['.html', '.htm'],
                'patterns': [
                    (r'<script.*src\s*=\s*[\'"].*[\'"]', 'LOW', 'External Scripts', 'Loading external JavaScript files'),
                    (r'on\w+\s*=\s*[\'"].*javascript:', 'HIGH', 'XSS Vulnerability', 'Inline JavaScript event handlers'),
                    (r'<iframe', 'MEDIUM', 'Clickjacking', 'Use of iframe elements'),
                ]
            },
            'dart': {
                'extensions': ['.dart'],
                'patterns': [
                    (r'Process\.run\s*\(', 'MEDIUM', 'Command Injection', 'Process execution without validation'),
                    (r'password|secret|key\s*=\s*[\'"][^\'"]*[\'"]', 'MEDIUM', 'Hardcoded Credentials', 'Potential hardcoded credentials'),
                ]
            },
            'scala': {
                'extensions': ['.scala'],
                'patterns': [
                    (r'eval\s*\(', 'CRITICAL', 'Code Injection', 'Use of eval() in Scala'),
                    (r'Runtime\.getRuntime\.exec\s*\(', 'HIGH', 'Command Injection', 'Runtime command execution'),
                ]
            },
            'lua': {
                'extensions': ['.lua'],
                'patterns': [
                    (r'loadstring\s*\(', 'CRITICAL', 'Code Injection', 'Use of loadstring() can execute arbitrary Lua code'),
                    (r'os\.execute\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                ]
            },
            'perl': {
                'extensions': ['.pl', '.pm'],
                'patterns': [
                    (r'eval\s+', 'CRITICAL', 'Code Injection', 'Use of eval in Perl scripts'),
                    (r'system\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                ]
            },
            'r': {
                'extensions': ['.r', '.R'],
                'patterns': [
                    (r'eval\s*\(', 'HIGH', 'Code Injection', 'Use of eval() in R scripts'),
                    (r'system\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                ]
            },
            'matlab': {
                'extensions': ['.m'],
                'patterns': [
                    (r'eval\s*\(', 'HIGH', 'Code Injection', 'Use of eval() in MATLAB scripts'),
                ]
            },
            'haskell': {
                'extensions': ['.hs'],
                'patterns': [
                    (r'unsafePerformIO', 'HIGH', 'Unsafe Operations', 'Use of unsafe IO operations in Haskell'),
                ]
            },
            'clojure': {
                'extensions': ['.clj'],
                'patterns': [
                    (r'eval\s+', 'CRITICAL', 'Code Injection', 'Use of eval in Clojure'),
                ]
            },
            'erlang': {
                'extensions': ['.erl'],
                'patterns': [
                    (r'os:cmd\s*\(', 'MEDIUM', 'Command Injection', 'System command execution in Erlang'),
                ]
            },
            'elixir': {
                'extensions': ['.ex', '.exs'],
                'patterns': [
                    (r'Code\.eval_string\s*\(', 'CRITICAL', 'Code Injection', 'Use of Code.eval_string in Elixir'),
                    (r'System\.cmd\s*\(', 'MEDIUM', 'Command Injection', 'System command execution'),
                ]
            },
            'fortran': {
                'extensions': ['.f', '.f90', '.f95', '.for'],
                'patterns': [
                    (r'CALL\s+SYSTEM\s*\(', 'MEDIUM', 'Command Injection', 'System command execution in Fortran'),
                ]
            },
            'cobol': {
                'extensions': ['.cob', '.cbl'],
                'patterns': [
                    (r'CALL\s+[\'"]SYSTEM[\'"]', 'MEDIUM', 'Command Injection', 'System command execution in COBOL'),
                ]
            },
            'assembly': {
                'extensions': ['.asm', '.s'],
                'patterns': [
                    (r';.*password|secret|key', 'LOW', 'Information Disclosure', 'Potential sensitive data in comments'),
                ]
            }
        }

    def _get_supported_extensions(self) -> List[str]:
        """Get all supported file extensions"""
        extensions = []
        for lang_data in self.language_patterns.values():
            extensions.extend(lang_data['extensions'])
        return extensions

    def detect_language(self, file_path: str) -> Optional[str]:
        """Detect programming language based on file extension"""
        file_ext = Path(file_path).suffix.lower()
        for language, lang_data in self.language_patterns.items():
            if file_ext in lang_data['extensions']:
                return language
        return None

    def clone_repository(self, repo_url: str) -> str:
        """Clone a Git repository to a temporary directory"""
        temp_dir = tempfile.mkdtemp(prefix="scanops_")
        try:
            git.Repo.clone_from(repo_url, temp_dir)
            return temp_dir
        except Exception as e:
            shutil.rmtree(temp_dir)
            raise ValueError(f"Failed to clone repository: {str(e)}")

    def scan_file(self, file_path: str, content: str) -> List[Dict]:
        """Scan a single file for vulnerabilities"""
        language = self.detect_language(file_path)
        if not language:
            return []

        findings = []
        lang_patterns = self.language_patterns[language]['patterns']

        for pattern, severity, vuln_type, description in lang_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)
            if matches:
                findings.append({
                    'file': str(file_path),
                    'language': language,
                    'vulnerability': vuln_type,
                    'severity': severity,
                    'description': description,
                    'matches': len(matches),
                    'pattern': pattern
                })

        return findings

    def scan_directory(self, directory: str) -> Dict:
        """Scan all files in a directory"""
        results = {
            'findings': [],
            'file_count': 0,
            'languages': {},
            'severity_breakdown': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
            'vulnerability_types': {}
        }

        for root, dirs, files in os.walk(directory):
            # Skip common directories
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', '.venv', 'venv']]

            for file in files:
                file_path = os.path.join(root, file)
                file_ext = Path(file_path).suffix.lower()

                if file_ext in self.supported_extensions:
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()

                        findings = self.scan_file(file_path, content)
                        if findings:
                            results['findings'].extend(findings)
                            results['file_count'] += 1

                            # Update language statistics
                            language = self.detect_language(file_path)
                            if language:
                                results['languages'][language] = results['languages'].get(language, 0) + 1

                            # Update severity breakdown
                            for finding in findings:
                                severity = finding['severity']
                                vuln_type = finding['vulnerability']
                                results['severity_breakdown'][severity] += 1
                                results['vulnerability_types'][vuln_type] = results['vulnerability_types'].get(vuln_type, 0) + 1

                    except Exception as e:
                        # Skip files that can't be read
                        continue

        return results

    def analyze_with_ai(self, findings: List[Dict], api_key: str) -> Dict:
        """Analyze findings with AI for detailed explanations"""
        if not findings:
            return {'summary': 'No vulnerabilities found.', 'recommendations': []}

        # Group findings by type for AI analysis
        vuln_summary = {}
        for finding in findings:
            vuln_type = finding['vulnerability']
            if vuln_type not in vuln_summary:
                vuln_summary[vuln_type] = {
                    'count': 0,
                    'severity': finding['severity'],
                    'files': [],
                    'languages': set()
                }
            vuln_summary[vuln_type]['count'] += 1
            vuln_summary[vuln_type]['files'].append(finding['file'])
            vuln_summary[vuln_type]['languages'].add(finding['language'])

        # Create AI prompt
        prompt = f"""
        Analyze these security vulnerabilities found in a code scan:

        {json.dumps(vuln_summary, indent=2)}

        Provide a JSON response with:
        1. "summary": A brief executive summary of the security posture
        2. "recommendations": List of prioritized remediation steps
        3. "risk_assessment": Overall risk level (LOW/MEDIUM/HIGH/CRITICAL)
        4. "detailed_findings": Analysis of each vulnerability type with explanations
        """

        try:
            import google.genai as genai
            client = genai.Client(api_key=api_key)
            model = 'gemini-2.0-flash'

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            return {
                'error': f'AI analysis failed: {str(e)}',
                'summary': f'Found {len(findings)} vulnerabilities across {len(set(f["file"] for f in findings))} files.',
                'recommendations': ['Review all findings manually', 'Implement secure coding practices']
            }