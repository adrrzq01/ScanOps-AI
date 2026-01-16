import React, { useState } from 'react';
import VisualAnalytics from './VisualAnalytics';

const AdvancedCodeScanner = ({ onScan, loading, darkMode }) => {
    const [target, setTarget] = useState('');
    const [includeAi, setIncludeAi] = useState(true);
    const [scanResults, setScanResults] = useState(null);
    const [showAnalytics, setShowAnalytics] = useState(false);

    const handleScan = async () => {
        if (!target.trim()) {
            alert('Please enter a target (GitHub URL or local directory path)');
            return;
        }

        const results = await onScan({
            target: target.trim(),
            include_ai: includeAi
        });

        if (results && !results.error) {
            setScanResults(results);
            setShowAnalytics(true);
        }
    };

    const handleGeneratePDF = async () => {
        if (!scanResults) return;

        try {
            // This would call the PDF generation API
            const response = await fetch('/api/generate-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                },
                body: JSON.stringify({
                    scan_data: scanResults,
                    ai_analysis: scanResults.ai_analysis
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
                alert('Failed to generate PDF report');
            }
        } catch (error) {
            console.error('PDF generation error:', error);
            alert('Failed to generate PDF report');
        }
    };

    const theme = {
        bg: darkMode ? '#0f172a' : '#f8fafc',
        text: darkMode ? '#e2e8f0' : '#334155',
        border: darkMode ? '#334155' : '#e2e8f0',
        cardBg: darkMode ? '#1e293b' : '#ffffff',
        inputBg: darkMode ? '#0f172a' : '#f1f5f9',
        accent: '#3b82f6',
        danger: '#ef4444',
        success: '#22c55e'
    };

    if (showAnalytics && scanResults) {
        return (
            <div>
                <div style={{
                    display: 'flex',
                    gap: '1rem',
                    marginBottom: '2rem',
                    justifyContent: 'center'
                }}>
                    <button
                        onClick={() => setShowAnalytics(false)}
                        style={{
                            background: theme.accent,
                            color: 'white',
                            border: 'none',
                            padding: '10px 20px',
                            borderRadius: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        🔙 Back to Scanner
                    </button>
                    <button
                        onClick={handleGeneratePDF}
                        style={{
                            background: theme.success,
                            color: 'white',
                            border: 'none',
                            padding: '10px 20px',
                            borderRadius: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        📄 Generate PDF Report
                    </button>
                </div>
                <VisualAnalytics scanData={scanResults} darkMode={darkMode} />
            </div>
        );
    }

    return (
        <div style={{
            background: theme.cardBg,
            padding: '2rem',
            borderRadius: '12px',
            border: `1px solid ${theme.border}`
        }}>
            <h3 style={{ marginTop: 0, color: theme.accent, fontSize: '1.25rem' }}>
                🔍 Advanced Code Audit (25+ Languages)
            </h3>

            <div style={{ marginBottom: '1.5rem' }}>
                <label style={{
                    display: 'block',
                    marginBottom: '0.5rem',
                    fontWeight: 'bold',
                    color: theme.text
                }}>
                    Target (GitHub URL or Local Directory):
                </label>
                <input
                    type="text"
                    placeholder="https://github.com/user/repo or /path/to/local/code"
                    value={target}
                    onChange={(e) => setTarget(e.target.value)}
                    style={{
                        width: '100%',
                        padding: '12px',
                        background: theme.inputBg,
                        border: `1px solid ${theme.border}`,
                        color: theme.text,
                        fontFamily: 'monospace',
                        borderRadius: '6px',
                        fontSize: '14px'
                    }}
                />
                <small style={{
                    color: darkMode ? '#94a3b8' : '#64748b',
                    marginTop: '0.5rem',
                    display: 'block'
                }}>
                    💡 Supports GitHub/GitLab repositories or local directories.
                    Scans 25+ languages including Python, JavaScript, Java, C++, Go, Rust, and more.
                </small>
            </div>

            <div style={{ marginBottom: '1.5rem' }}>
                <label style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    fontWeight: 'bold',
                    color: theme.text,
                    cursor: 'pointer'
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
                    display: 'block'
                }}>
                    Provides detailed explanations and remediation recommendations
                </small>
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
                <button
                    onClick={handleScan}
                    disabled={loading}
                    style={{
                        background: loading ? '#64748b' : theme.success,
                        color: 'white',
                        border: 'none',
                        padding: '12px 24px',
                        cursor: loading ? 'not-allowed' : 'pointer',
                        borderRadius: '6px',
                        fontWeight: 'bold',
                        flex: 1
                    }}
                >
                    {loading ? "🔍 SCANNING..." : "🚀 Start Advanced Scan"}
                </button>
            </div>

            {/* Supported Languages Preview */}
            <div style={{
                marginTop: '2rem',
                padding: '1rem',
                background: darkMode ? '#0f172a' : '#f8fafc',
                borderRadius: '8px',
                border: `1px solid ${theme.border}`
            }}>
                <h4 style={{ marginTop: 0, color: theme.text }}>🌍 Supported Languages:</h4>
                <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))',
                    gap: '0.5rem',
                    fontSize: '0.85rem',
                    color: darkMode ? '#94a3b8' : '#64748b'
                }}>
                    {[
                        'Python', 'JavaScript', 'TypeScript', 'Java', 'C#', 'C++', 'C',
                        'Go', 'Rust', 'PHP', 'Ruby', 'Swift', 'Kotlin', 'Dart',
                        'Scala', 'Lua', 'Perl', 'R', 'Bash', 'PowerShell', 'SQL',
                        'HTML', 'CSS', 'YAML', 'Dockerfile', 'MATLAB'
                    ].map(lang => (
                        <span key={lang} style={{
                            background: darkMode ? '#1e293b' : '#e2e8f0',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            textAlign: 'center'
                        }}>
                            {lang}
                        </span>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default AdvancedCodeScanner;