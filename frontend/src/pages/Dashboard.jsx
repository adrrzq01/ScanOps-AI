import { useState, useContext, useReducer } from 'react';
import { AuthContext } from '../context/AuthContext';
import { scanAPI } from '../services/api';
// PDF generation is now handled by the backend
import CodeAuditPanel from '../components/CodeAuditPanel';
import RedTeamConsole from '../components/RedTeamConsole';
import VisualAnalytics from '../components/VisualAnalytics';
import logo from '../assets/logo.png';

// State management with useReducer
const initialState = {
    output: null,
    loadingStates: {
        scanning: false,
        auditing: false,
        attacking: false,
        analyzing: false,
        refreshing: false
    },
    mode: 'scan', // scan, audit, attack
    simpleTarget: '',
    aiResult: null,
    darkMode: true,
    error: null
};

function dashboardReducer(state, action) {
    switch (action.type) {
        case 'SET_LOADING':
            return {
                ...state,
                loadingStates: { ...state.loadingStates, [action.operation]: action.payload }
            };
        case 'SET_OUTPUT':
            return { ...state, output: action.payload, error: null };
        case 'SET_MODE':
            return { ...state, mode: action.payload };
        case 'SET_TARGET':
            return { ...state, simpleTarget: action.payload };
        case 'SET_AI_RESULT':
            return { ...state, aiResult: action.payload };
        case 'SET_ERROR':
            return { ...state, error: action.payload };
        case 'TOGGLE_DARK_MODE':
            return { ...state, darkMode: !state.darkMode };
        default:
            return state;
    }
}

const Dashboard = () => {
    const { logout, user } = useContext(AuthContext);
    const [state, dispatch] = useReducer(dashboardReducer, initialState);

    const handleScan = async () => {
        dispatch({ type: 'SET_LOADING', operation: 'refreshing', payload: true });
        dispatch({ type: 'SET_OUTPUT', payload: null });
        try {
            // Fetch logs from the API
            const res = await scanAPI.getLogs();
            dispatch({ type: 'SET_OUTPUT', payload: res.data });
        } catch (err) {
            dispatch({ type: 'SET_ERROR', payload: "Failed to connect to backend" });
            dispatch({ type: 'SET_OUTPUT', payload: { error: "Failed to connect to backend" } });
        } finally {
            dispatch({ type: 'SET_LOADING', operation: 'refreshing', payload: false });
        }
    };

    // Handler for Mode 1 (Simple Scan)
    const executeSimpleScan = async () => {
        if (!state.simpleTarget) return alert("Please enter a target IP.");
        dispatch({ type: 'SET_LOADING', operation: 'scanning', payload: true });
        try {
            await scanAPI.runNetworkScan(state.simpleTarget);
            await handleScan(); // Wait for logs refresh
        } catch (err) {
            alert("Scan failed: " + (err.response?.data?.error || err.message));
        } finally {
            dispatch({ type: 'SET_LOADING', operation: 'scanning', payload: false });
        }
    };

    // Handler for Mode 2 (Audit) - Now includes advanced scanning
    const executeAudit = async (data) => {
        dispatch({ type: 'SET_LOADING', operation: 'auditing', payload: true });
        try {
            const result = await scanAPI.runCodeAudit(data);
            
            // If advanced scan returned results with findings, store them for analytics
            if (result && result.findings) {
                dispatch({ type: 'SET_OUTPUT', payload: result.findings.map(f => ({
                    id: Date.now() + Math.random(),
                    scan_type: f.vulnerability || 'Code Audit',
                    target: f.file || data.target || 'Unknown',
                    result: f.description || f.vulnerability,
                    severity: f.severity || 'MEDIUM',
                    timestamp: new Date().toISOString()
                }))});
                
                // Store full results for analytics
                if (result.ai_analysis) {
                    dispatch({ type: 'SET_AI_RESULT', payload: result.ai_analysis });
                }
            } else {
                // Traditional audit - just refresh logs
                await handleScan();
            }
        } catch (err) {
            alert("Audit failed: " + (err.response?.data?.error || err.message));
        } finally {
            dispatch({ type: 'SET_LOADING', operation: 'auditing', payload: false });
        }
    };

    // Handler for Mode 3 (Attack)
    const executeAttack = async (data) => {
        dispatch({ type: 'SET_LOADING', operation: 'attacking', payload: true });
        try {
            await scanAPI.runAttack(data.url, data.vectors, data.permission_confirmed || false);
            dispatch({ type: 'SET_OUTPUT', payload: null }); // Clear previous output
            await handleScan(); // Wait for logs refresh
        } catch (err) {
            const status = err.response?.status;
            const errorData = err.response?.data;

            // Handle permission error gracefully
            if (status === 403 && errorData?.requires_confirmation) {
                // This is expected - user needs to confirm via RedTeamConsole modal
                dispatch({ type: 'SET_OUTPUT', payload: null });
            } else {
                const errorMsg = errorData?.error || err.message;
                alert("Attack failed: " + errorMsg);
            }
        } finally {
            dispatch({ type: 'SET_LOADING', operation: 'attacking', payload: false });
        }
    };

    const handleClearLogs = async () => {
        if (!window.confirm("Are you sure you want to clear all logs? This cannot be undone.")) return;
        try {
            await scanAPI.clearLogs();
            dispatch({ type: 'SET_OUTPUT', payload: [] }); // Clear local view
        } catch (err) {
            alert("Failed to clear logs");
        }
    };

    const handleAIAnalysis = async () => {
        dispatch({ type: 'SET_LOADING', operation: 'analyzing', payload: true });
        dispatch({ type: 'SET_AI_RESULT', payload: null });
        try {
            const res = await scanAPI.runAIAnalysis();
            dispatch({ type: 'SET_AI_RESULT', payload: res.data });
        } catch (err) {
            alert("AI Analysis Failed: " + (err.response?.data?.error || err.message));
        } finally {
            dispatch({ type: 'SET_LOADING', operation: 'analyzing', payload: false });
        }
    };

    // Handler for PDF generation
    const handleGeneratePDF = async () => {
        if (!state.output || state.output.length === 0) {
            alert("No scan results to generate PDF. Please run a scan first.");
            return;
        }

        try {
            const scanData = {
                scan_id: `SCAN-${Date.now()}`,
                target: state.output[0]?.target || 'Multiple Targets',
                vulnerabilities: state.output.map((log) => ({
                    type: log.scan_type,
                    severity: log.severity,
                    description: log.result,
                })),
                file_count: state.output.length,
                severity_breakdown: {
                    'CRITICAL': state.output.filter(log => log.severity === 'CRITICAL').length,
                    'HIGH': state.output.filter(log => log.severity === 'HIGH').length,
                    'MEDIUM': state.output.filter(log => log.severity === 'MEDIUM').length,
                    'LOW': state.output.filter(log => log.severity === 'LOW').length,
                },
                findings: state.output
            };

            const response = await fetch('/api/generate-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                },
                body: JSON.stringify({
                    scan_data: scanData,
                    ai_analysis: state.aiResult
                })
            });

            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `scanops_report_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.pdf`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            } else {
                const error = await response.json();
                alert("Failed to generate PDF: " + (error.error || "Unknown error"));
            }
        } catch (err) {
            alert("Failed to generate PDF: " + err.message);
        }
    };

    const theme = {
        bg: state.darkMode ? '#0f172a' : '#f8fafc',
        text: state.darkMode ? '#e2e8f0' : '#334155',
        border: state.darkMode ? '#334155' : '#e2e8f0',
        cardBg: state.darkMode ? '#1e293b' : '#ffffff',
        inputBg: state.darkMode ? '#0f172a' : '#f1f5f9',
        headerBorder: state.darkMode ? '#1e293b' : '#e2e8f0',
        shadow: state.darkMode ? '0 4px 6px -1px rgba(0, 0, 0, 0.5)' : '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
        accent: '#3b82f6',
        danger: '#ef4444',
        success: '#22c55e'
    };

    const btnStyle = (isActive, color) => ({
        textAlign: 'left',
        padding: '12px 16px',
        background: isActive ? (color || theme.accent) : 'transparent',
        color: isActive ? '#ffffff' : theme.text,
        border: isActive ? 'none' : `1px solid ${theme.border}`,
        borderRadius: '8px',
        cursor: 'pointer',
        fontWeight: '600',
        transition: 'all 0.2s ease',
        display: 'flex', alignItems: 'center', gap: '10px'
    });

    return (
        <div style={{ background: theme.bg, minHeight: '100vh', color: theme.text, fontFamily: 'system-ui, -apple-system, sans-serif', transition: 'all 0.3s' }}>
            <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `1px solid ${theme.headerBorder}`, padding: '1rem 2rem', background: theme.cardBg, boxShadow: theme.shadow, position: 'sticky', top: 0, zIndex: 10 }}>
                <h1 style={{ color: '#ff4444', margin: 0, display: 'flex', alignItems: 'center', gap: '15px' }}>
                    <img src={logo} alt="Logo" style={{ height: '50px' }} /> ScanOps AI
                </h1>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                    <button onClick={() => dispatch({ type: 'TOGGLE_DARK_MODE' })} style={{ background: 'transparent', border: `1px solid ${theme.border}`, color: theme.text, padding: '8px', borderRadius: '4px', cursor: 'pointer' }}>
                        {state.darkMode ? '☀️ Light Mode' : '🌙 Dark Mode'}
                    </button>
                    <span style={{ color: '#58a6ff' }}>Operator: {user}</span>
                    <button onClick={logout} style={{ background: '#da3633', color: 'white', border: 'none', padding: '8px 16px', cursor: 'pointer', borderRadius: '4px' }}>LOGOUT</button>
                </div>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr', gap: '2rem', padding: '2rem', maxWidth: '1600px', margin: '0 auto' }}>
                {/* Sidebar */}
                <aside style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <button onClick={() => dispatch({ type: 'SET_MODE', payload: 'scan' })} style={btnStyle(state.mode === 'scan')}>
                        📡 Mode 1: Network Recon
                    </button>
                    <button onClick={() => dispatch({ type: 'SET_MODE', payload: 'audit' })} style={btnStyle(state.mode === 'audit')}>
                        🔍 Mode 2: Code Audit
                    </button>
                    <button onClick={() => dispatch({ type: 'SET_MODE', payload: 'attack' })} style={btnStyle(state.mode === 'attack')}>
                        ⚔️ Mode 3: Active Exploitation
                    </button>
                    <button onClick={handleAIAnalysis} disabled={state.loadingStates.analyzing} style={{ ...btnStyle(false, '#8b5cf6'), marginTop: '1rem', background: 'linear-gradient(135deg, #6366f1, #8b5cf6)', color: 'white', border: 'none' }}>
                        {state.loadingStates.analyzing ? "🤖 ANALYZING..." : "🤖 Run AI Risk Analysis"}
                    </button>
                    <button onClick={handleGeneratePDF} style={{ ...btnStyle(false, '#059669'), marginTop: '0.5rem', background: '#10b981', color: 'white', border: 'none' }}>
                        📄 Generate PDF Report
                    </button>
                    <button onClick={handleScan} disabled={state.loadingStates.refreshing} style={{ ...btnStyle(false), marginTop: '2rem', background: theme.success, color: 'white', border: 'none', justifyContent: 'center' }}>
                        {state.loadingStates.refreshing ? "🔄 REFRESHING..." : "🔄 Refresh Logs"}
                    </button>
                    <button onClick={handleClearLogs} style={{ ...btnStyle(false), marginTop: '0.5rem', background: theme.danger, color: 'white', border: 'none', justifyContent: 'center' }}>
                        🗑️ Clear Logs
                    </button>
                </aside>

                {/* Main Content */}
                <main style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                    
                    {/* Control Panel */}
                    <div style={{ background: theme.cardBg, padding: '2rem', borderRadius: '12px', border: `1px solid ${theme.border}`, boxShadow: theme.shadow }}>
                        {state.mode === 'scan' && (
                            <div>
                                <h3 style={{ marginTop: 0, color: theme.accent, fontSize: '1.25rem' }}>📡 Network Recon</h3>
                                <div style={{ display: 'flex', gap: '1rem' }}>
                                    <input
                                        type="text"
                                        placeholder="127.0.0.1 or google.com"
                                        value={state.simpleTarget}
                                        onChange={(e) => dispatch({ type: 'SET_TARGET', payload: e.target.value })}
                                        style={{ flex: 1, padding: '12px', background: theme.inputBg, border: `1px solid ${theme.border}`, color: theme.text, fontFamily: 'monospace', borderRadius: '6px' }}
                                    />
                                    <button onClick={executeSimpleScan} disabled={state.loadingStates.scanning} style={{ background: theme.success, color: 'white', border: 'none', padding: '12px 24px', cursor: 'pointer', borderRadius: '6px', fontWeight: 'bold' }}>
                                        {state.loadingStates.scanning ? "SCANNING..." : "SCAN NETWORK"}
                                    </button>
                                </div>
                            </div>
                        )}

                        {state.mode === 'audit' && (
                            <CodeAuditPanel onScan={executeAudit} loading={state.loadingStates.auditing} darkMode={state.darkMode} />
                        )}

                        {state.mode === 'attack' && (
                            <RedTeamConsole onAttack={executeAttack} loading={state.loadingStates.attacking} darkMode={state.darkMode} />
                        )}
                    </div>

                    <div style={{ background: theme.cardBg, padding: '2rem', borderRadius: '12px', border: `1px solid ${theme.border}`, boxShadow: theme.shadow }}>
                        <h2 style={{ marginTop: 0, fontSize: '1.5rem' }}>System Logs</h2>
                        {state.loadingStates.refreshing && <p style={{ color: '#e3b341' }}>Accessing Mainframe...</p>}

                        {state.aiResult && (
                            <div style={{ marginBottom: '2rem', padding: '1.5rem', border: '1px solid #8b5cf6', borderRadius: '8px', background: state.darkMode ? '#2e1065' : '#f5f3ff' }}>
                                <h3 style={{ color: '#a78bfa', marginTop: 0 }}>🤖 AI CISO Report</h3>
                                {state.aiResult.error ? (
                                    <p style={{ color: theme.danger }}><strong>Error:</strong> {state.aiResult.error}</p>
                                ) : state.aiResult.ai_response ? (
                                    <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'monospace', color: theme.text, fontSize: '0.9rem' }}>
                                        {state.aiResult.ai_response}
                                    </pre>
                                ) : (
                                    <p>Score: {state.aiResult.score} / 100<br/>{state.aiResult.summary}</p>
                                )}
                            </div>
                        )}
                        
                        {state.output && Array.isArray(state.output) ? (
                            <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '1rem', fontSize: '0.95rem' }}>
                                <thead>
                                    <tr style={{ borderBottom: `2px solid ${theme.border}`, textAlign: 'left' }}>
                                        <th style={{ padding: '12px', color: theme.accent }}>Type</th>
                                        <th style={{ padding: '12px', color: theme.accent }}>Target</th>
                                        <th style={{ padding: '12px', color: theme.accent }}>Result</th>
                                        <th style={{ padding: '12px', color: theme.accent }}>Severity</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {state.output.map((log) => (
                                        <tr key={log.id} style={{ borderBottom: `1px solid ${theme.border}` }}>
                                            <td style={{ padding: '12px', fontFamily: 'monospace' }}>{log.scan_type}</td>
                                            <td style={{ padding: '12px', fontFamily: 'monospace' }}>{log.target}</td>
                                            <td style={{ padding: '12px' }}>{log.result}</td>
                                            <td style={{ padding: '12px', fontWeight: 'bold', color: log.severity === 'CRITICAL' ? '#ef4444' : log.severity === 'HIGH' ? '#f59e0b' : theme.text }}>
                                                {log.severity}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        ) : (
                            <p style={{ padding: '1rem', textAlign: 'center', color: '#64748b' }}>No logs retrieved. Click "Refresh Logs".</p>
                        )}
                    </div>
                </main>
            </div>
        </div>
    );
};

export default Dashboard;