import { useState, useContext } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';

const Dashboard = () => {
    const { logout, user } = useContext(AuthContext);
    const [output, setOutput] = useState(null);
    const [loading, setLoading] = useState(false);
    const [mode, setMode] = useState('scan'); // scan, audit, attack

    const handleScan = async () => {
        setLoading(true);
        setOutput(null);
        try {
            // Fetch logs from the API
            const res = await axios.get('http://127.0.0.1:5001/api/logs');
            setOutput(res.data);
        } catch (err) {
            setOutput({ error: "Failed to connect to backend" });
        }
        setLoading(false);
    };

    return (
        <div style={{ padding: '2rem', background: '#0d1117', minHeight: '100vh', color: '#c9d1d9', fontFamily: 'monospace' }}>
            <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #30363d', paddingBottom: '1rem', marginBottom: '2rem' }}>
                <h1 style={{ color: '#ff4444', margin: 0 }}>ScanOps AI :: Enterprise Command</h1>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                    <span style={{ color: '#58a6ff' }}>Operator: {user}</span>
                    <button onClick={logout} style={{ background: '#da3633', color: 'white', border: 'none', padding: '8px 16px', cursor: 'pointer', borderRadius: '4px' }}>LOGOUT</button>
                </div>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: '250px 1fr', gap: '2rem' }}>
                {/* Sidebar */}
                <aside style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <button onClick={() => setMode('scan')} style={{ textAlign: 'left', padding: '10px', background: mode === 'scan' ? '#1f6feb' : '#21262d', color: 'white', border: 'none', cursor: 'pointer' }}>
                        📡 Mode 1: Network Recon
                    </button>
                    <button onClick={() => setMode('audit')} style={{ textAlign: 'left', padding: '10px', background: mode === 'audit' ? '#1f6feb' : '#21262d', color: 'white', border: 'none', cursor: 'pointer' }}>
                        🔍 Mode 2: Code Audit
                    </button>
                    <button onClick={() => setMode('attack')} style={{ textAlign: 'left', padding: '10px', background: mode === 'attack' ? '#1f6feb' : '#21262d', color: 'white', border: 'none', cursor: 'pointer' }}>
                        ⚔️ Mode 3: Active Exploitation
                    </button>
                    <button onClick={handleScan} style={{ marginTop: '2rem', padding: '10px', background: '#238636', color: 'white', border: 'none', cursor: 'pointer' }}>
                        🔄 Refresh Logs
                    </button>
                </aside>

                {/* Main Content */}
                <main style={{ background: '#161b22', padding: '1rem', borderRadius: '6px', border: '1px solid #30363d' }}>
                    <h2>System Logs</h2>
                    {loading && <p style={{ color: '#e3b341' }}>Accessing Mainframe...</p>}
                    
                    {output && Array.isArray(output) ? (
                        <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '1rem' }}>
                            <thead>
                                <tr style={{ borderBottom: '1px solid #30363d', textAlign: 'left' }}>
                                    <th style={{ padding: '8px', color: '#79c0ff' }}>Type</th>
                                    <th style={{ padding: '8px', color: '#79c0ff' }}>Target</th>
                                    <th style={{ padding: '8px', color: '#79c0ff' }}>Result</th>
                                    <th style={{ padding: '8px', color: '#79c0ff' }}>Severity</th>
                                </tr>
                            </thead>
                            <tbody>
                                {output.map((log) => (
                                    <tr key={log.id} style={{ borderBottom: '1px solid #21262d' }}>
                                        <td style={{ padding: '8px' }}>{log.scan_type}</td>
                                        <td style={{ padding: '8px' }}>{log.target}</td>
                                        <td style={{ padding: '8px' }}>{log.result}</td>
                                        <td style={{ padding: '8px', color: log.severity === 'CRITICAL' ? '#ff7b72' : log.severity === 'HIGH' ? '#d2a8ff' : '#c9d1d9' }}>
                                            {log.severity}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No logs retrieved. Click "Refresh Logs".</p>
                    )}
                </main>
            </div>
        </div>
    );
};

export default Dashboard;