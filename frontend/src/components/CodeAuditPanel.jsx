import { useState } from 'react';
import axios from 'axios';

const CodeAuditPanel = ({ onScan, loading, darkMode }) => {
    const [auditType, setAuditType] = useState('local'); // 'local', 'github', 'zip'
    const [path, setPath] = useState('');
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [includeAi, setIncludeAi] = useState(true);
    const [scanResults, setScanResults] = useState(null);
    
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
            const token = localStorage.getItem('token');
            const res = await axios.post('http://127.0.0.1:5001/api/upload/zip', formData, {
                headers: { 
                    'Content-Type': 'multipart/form-data',
                    'Authorization': `Bearer ${token}`
                }
            });
            // Run audit with cleanup=true
            onScan({ 
                target: res.data.path, 
                use_advanced: true, 
                include_ai: includeAi,
                cleanup: true 
            });
        } catch (err) {
            alert("Upload failed: " + (err.response?.data?.error || err.message));
        }
        setUploading(false);
    };

    return (
        <div>
            <h3 style={{ marginTop: 0, color: theme.accent, fontSize: '1.25rem' }}>🔍 Code Audit (SAST) - 25+ Languages</h3>
            
            <div style={{ marginBottom: '1rem' }}>
                <label style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    fontWeight: 'bold',
                    color: theme.text,
                    cursor: 'pointer',
                    marginBottom: '0.5rem'
                }}>
                    <input
                        type="checkbox"
                        checked={includeAi}
                        onChange={(e) => setIncludeAi(e.target.checked)}
                        style={{ cursor: 'pointer' }}
                    />
                    🤖 Include AI Analysis (Gemini)
                </label>
                <small style={{
                    color: darkMode ? '#94a3b8' : '#64748b',
                    marginLeft: '1.5rem',
                    display: 'block',
                    fontSize: '0.85rem'
                }}>
                    Provides detailed explanations and remediation recommendations
                </small>
            </div>
            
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
                    <button onClick={() => onScan({ 
                        target: path, 
                        use_advanced: true, 
                        include_ai: includeAi 
                    })} disabled={loading || !path.trim()} style={{ background: '#22c55e', color: 'white', border: 'none', padding: '12px 24px', cursor: 'pointer', borderRadius: '6px', fontWeight: 'bold' }}>
                        {loading ? "AUDITING..." : "START AUDIT"}
                    </button>
                )}
            </div>
        </div>
    );
};
export default CodeAuditPanel;