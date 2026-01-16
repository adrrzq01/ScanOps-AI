import os

def finalize_frontend():
    root = os.path.dirname(os.path.abspath(__file__))
    frontend_root = os.path.join(root, "frontend")
    src_components = os.path.join(frontend_root, "src", "components")
    
    # 1. Create package.json
    pkg_json = r'''{
  "name": "scanops-ai-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
}'''
    with open(os.path.join(frontend_root, "package.json"), "w") as f:
        f.write(pkg_json)

    # 2. Create vite.config.js
    vite_config = r'''import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  }
})'''
    with open(os.path.join(frontend_root, "vite.config.js"), "w") as f:
        f.write(vite_config)

    # 3. Create Missing Components
    os.makedirs(src_components, exist_ok=True)
    
    # CodeAuditPanel.jsx Stub
    audit_code = r'''import { useState } from 'react';
import axios from 'axios';

const CodeAuditPanel = ({ onScan, loading, darkMode }) => {
    const [auditType, setAuditType] = useState('local'); // 'local', 'github', 'zip'
    const [path, setPath] = useState('');
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    
    const theme = {
        bg: darkMode ? '#0f172a' : '#f1f5f9',
        border: darkMode ? '#334155' : '#e2e8f0',
        text: darkMode ? '#e2e8f0' : '#334155',
        inputBg: darkMode ? '#1e293b' : '#ffffff',
        accent: '#3b82f6'
    };

    const handleBrowse = async () => {
        try {
            const res = await axios.get('http://127.0.0.1:5001/api/utils/browse');
            if (res.data.path) {
                setPath(res.data.path);
            }
        } catch (err) {
            alert("Could not open file picker. Please type path manually.");
        }
    };

    const handleZipUpload = async () => {
        if (!file) return alert("Please select a ZIP file");
        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const res = await axios.post('http://127.0.0.1:5001/api/upload/zip', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            // Run audit with cleanup=true
            onScan({ type: 'zip', path: res.data.path, cleanup: true });
        } catch (err) {
            alert("Upload failed: " + (err.response?.data?.error || err.message));
        }
        setUploading(false);
    };

    return (
        <div>
            <h3 style={{ marginTop: 0, color: theme.accent, fontSize: '1.25rem' }}>🔍 Code Audit (SAST)</h3>
            
            <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                <button 
                    onClick={() => setAuditType('local')}
                    style={{ 
                        background: auditType === 'local' ? theme.accent : 'transparent', 
                        color: auditType === 'local' ? 'white' : theme.text,
                        border: `1px solid ${theme.border}`, padding: '8px 16px', cursor: 'pointer', borderRadius: '6px', fontWeight: '500' 
                    }}
                >
                    📂 Local Folder
                </button>
                <button 
                    onClick={() => setAuditType('github')}
                    style={{ 
                        background: auditType === 'github' ? theme.accent : 'transparent', 
                        color: auditType === 'github' ? 'white' : theme.text,
                        border: `1px solid ${theme.border}`, padding: '8px 16px', cursor: 'pointer', borderRadius: '6px', fontWeight: '500' 
                    }}
                >
                    🐙 GitHub Repo
                </button>
                <button 
                    onClick={() => setAuditType('zip')}
                    style={{ 
                        background: auditType === 'zip' ? theme.accent : 'transparent', 
                        color: auditType === 'zip' ? 'white' : theme.text,
                        border: `1px solid ${theme.border}`, padding: '8px 16px', cursor: 'pointer', borderRadius: '6px', fontWeight: '500' 
                    }}
                >
                    📦 Upload ZIP
                </button>
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
                {auditType === 'zip' ? (
                    <input 
                        type="file" 
                        accept=".zip"
                        onChange={(e) => setFile(e.target.files[0])}
                        style={{ flex: 1, padding: '12px', background: theme.inputBg, border: `1px solid ${theme.border}`, color: theme.text, borderRadius: '6px' }}
                    />
                ) : (
                    <input 
                        type="text" 
                        placeholder={auditType === 'local' ? "/home/user/projects/vulnerable-app" : "https://github.com/user/repo"}
                        value={path}
                        onChange={(e) => setPath(e.target.value)}
                        style={{ flex: 1, padding: '12px', background: theme.inputBg, border: `1px solid ${theme.border}`, color: theme.text, fontFamily: 'monospace', borderRadius: '6px' }}
                    />
                )}
                
                {auditType === 'local' && (
                    <button onClick={handleBrowse} disabled={loading} style={{ background: '#64748b', color: 'white', border: 'none', padding: '12px', cursor: 'pointer', borderRadius: '6px' }}>
                        📂 Browse
                    </button>
                )}

                {auditType === 'zip' ? (
                    <button onClick={handleZipUpload} disabled={loading || uploading} style={{ background: '#22c55e', color: 'white', border: 'none', padding: '12px 24px', cursor: 'pointer', borderRadius: '6px', fontWeight: 'bold' }}>
                        {uploading ? "UPLOADING..." : loading ? "AUDITING..." : "UPLOAD & SCAN"}
                    </button>
                ) : (
                    <button onClick={() => onScan({ type: auditType, path })} disabled={loading} style={{ background: '#22c55e', color: 'white', border: 'none', padding: '12px 24px', cursor: 'pointer', borderRadius: '6px', fontWeight: 'bold' }}>
                        {loading ? "AUDITING..." : "START AUDIT"}
                    </button>
                )}
            </div>
        </div>
    );
};
export default CodeAuditPanel;'''
    with open(os.path.join(src_components, "CodeAuditPanel.jsx"), "w") as f:
        f.write(audit_code)

    # RedTeamConsole.jsx Stub
    redteam_code = r'''import { useState } from 'react';

const RedTeamConsole = ({ onAttack, loading, darkMode }) => {
    const [url, setUrl] = useState('');
    
    const theme = {
        bg: darkMode ? '#0f172a' : '#f1f5f9',
        border: darkMode ? '#334155' : '#e2e8f0',
        text: darkMode ? '#e2e8f0' : '#334155',
        inputBg: darkMode ? '#1e293b' : '#ffffff',
        danger: '#ef4444'
    };

    return (
        <div>
            <h3 style={{ marginTop: 0, color: theme.danger, fontSize: '1.25rem' }}>⚔️ Active Exploitation</h3>
            <div style={{ display: 'flex', gap: '1rem' }}>
                <input 
                    type="text" 
                    placeholder="http://target-url.com/login"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    style={{ flex: 1, padding: '12px', background: theme.inputBg, border: `1px solid ${theme.border}`, color: theme.text, fontFamily: 'monospace', borderRadius: '6px' }}
                />
                <button onClick={() => onAttack({ url })} disabled={loading} style={{ background: theme.danger, color: 'white', border: 'none', padding: '12px 24px', cursor: 'pointer', borderRadius: '6px', fontWeight: 'bold' }}>
                    {loading ? "ATTACKING..." : "LAUNCH ATTACK"}
                </button>
            </div>
            <p style={{ color: '#94a3b8', fontSize: '0.9rem', marginTop: '0.5rem' }}>
                ⚠️ Warning: This will launch SQL Injection, XSS, and Directory Busting payloads.
            </p>
        </div>
    );
};
export default RedTeamConsole;'''
    with open(os.path.join(src_components, "RedTeamConsole.jsx"), "w") as f:
        f.write(redteam_code)

    print("✅ Frontend configuration complete. You can now run 'npm install' and 'npm run dev'.")

if __name__ == "__main__":
    finalize_frontend()