import os
import json
import google.genai as genai
from backend.database.db_manager import DBManager

class AIEngine:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
            self.model = 'gemini-2.0-flash'  # Updated model name
        self.db = DBManager()

    def analyze_logs(self):
        if not self.api_key:
            return {"summary": "AI Analysis Unavailable: Missing GEMINI_API_KEY", "score": 0}

        # Fetch recent logs
        conn = self.db.conn
        cursor = conn.execute("SELECT scan_type, target, result, severity FROM logs ORDER BY id DESC LIMIT 50")
        logs = cursor.fetchall()
        
        if not logs:
            return {"summary": "No data to analyze.", "score": 100}

        log_text = "\n".join([f"[{row[3]}] {row[0]} on {row[1]}: {row[2]}" for row in logs])
        
        prompt = f"""
        Act as a CISO. Analyze these security scan logs from ScanOps AI:
        {log_text}
        
        Provide a JSON response with:
        1. "summary": A brief executive summary.
        2. "score": A risk score (0-100, where 100 is safe).
        3. "fixes": A list of prioritized remediation steps.
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            return {"error": str(e)}

    def analyze_code(self, code_snippet, language="python"):
        if not self.api_key:
            return {"error": "Missing API Key"}

        prompt = f"""
        Analyze this {language} code snippet for security vulnerabilities.
        
        Code:
        ```{language}
        {code_snippet}
        ```
        
        Provide a JSON response with:
        1. "vulnerable": boolean
        2. "severity": "LOW", "MEDIUM", "HIGH", "CRITICAL" or "SAFE"
        3. "explanation": Technical explanation
        4. "fixed_code": The secure version of the code
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            return {"error": str(e)}

    def chat(self, message, history=[]):
        if not self.api_key:
            return {"response": "AI Unavailable"}

        # Construct context from history
        context = "\n".join([f"User: {h.get('user','')}\nAI: {h.get('ai','')}" for h in history[-5:]])
        prompt = f"You are ScanOps AI, an offensive security expert.\n\nContext:\n{context}\n\nUser: {message}\nAI:"
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            return {"response": response.text}
        except Exception as e:
            return {"error": str(e)}
