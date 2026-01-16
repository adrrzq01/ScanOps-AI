import { useState } from 'react';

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
export default RedTeamConsole;