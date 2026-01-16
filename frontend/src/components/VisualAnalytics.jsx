import React from 'react';
import Plot from 'react-plotly.js';

const VisualAnalytics = ({ scanData, darkMode }) => {
    if (!scanData || !scanData.findings) {
        return (
            <div style={{
                padding: '2rem',
                textAlign: 'center',
                color: darkMode ? '#e2e8f0' : '#334155'
            }}>
                <p>No scan data available for visualization</p>
            </div>
        );
    }

    const theme = {
        paper_bgcolor: darkMode ? '#1e293b' : '#ffffff',
        plot_bgcolor: darkMode ? '#0f172a' : '#f8fafc',
        font: {
            color: darkMode ? '#e2e8f0' : '#334155'
        },
        gridcolor: darkMode ? '#334155' : '#e2e8f0'
    };

    // Severity Breakdown Pie Chart
    const severityBreakdown = scanData.severity_breakdown || {};
    const severityData = Object.entries(severityBreakdown)
        .filter(([_, count]) => count > 0)
        .map(([severity, count]) => ({
            label: severity,
            value: count,
            color: {
                'CRITICAL': '#dc2626',
                'HIGH': '#ea580c',
                'MEDIUM': '#ca8a04',
                'LOW': '#16a34a'
            }[severity] || '#6b7280'
        }));

    // Language Distribution Bar Chart
    const languageData = scanData.languages || {};
    const languageChartData = Object.entries(languageData)
        .filter(([_, count]) => count > 0)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 10); // Top 10 languages

    // Vulnerability Types Bar Chart
    const vulnTypes = scanData.vulnerability_types || {};
    const vulnTypeData = Object.entries(vulnTypes)
        .filter(([_, count]) => count > 0)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 10); // Top 10 vulnerability types

    return (
        <div style={{
            padding: '2rem',
            background: darkMode ? '#0f172a' : '#f8fafc',
            color: darkMode ? '#e2e8f0' : '#334155'
        }}>
            <h2 style={{
                marginBottom: '2rem',
                color: darkMode ? '#60a5fa' : '#2563eb',
                textAlign: 'center'
            }}>
                📊 Security Analytics Dashboard
            </h2>

            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
                gap: '2rem',
                marginBottom: '2rem'
            }}>
                {/* Severity Breakdown */}
                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1.5rem',
                    borderRadius: '12px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    boxShadow: darkMode ? '0 4px 6px -1px rgba(0, 0, 0, 0.5)' : '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}>
                    <h3 style={{
                        marginTop: 0,
                        marginBottom: '1rem',
                        color: darkMode ? '#fbbf24' : '#d97706',
                        textAlign: 'center'
                    }}>
                        Severity Breakdown
                    </h3>
                    <Plot
                        data={[{
                            type: 'pie',
                            labels: severityData.map(d => d.label),
                            values: severityData.map(d => d.value),
                            marker: {
                                colors: severityData.map(d => d.color)
                            },
                            textinfo: 'label+percent',
                            textposition: 'outside',
                            hovertemplate: '%{label}: %{value} findings<br>%{percent}<extra></extra>'
                        }]}
                        layout={{
                            ...theme,
                            height: 300,
                            margin: { t: 20, b: 20, l: 20, r: 20 },
                            showlegend: false
                        }}
                        config={{ responsive: true, displayModeBar: false }}
                        style={{ width: '100%', height: '300px' }}
                    />
                </div>

                {/* Language Distribution */}
                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1.5rem',
                    borderRadius: '12px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    boxShadow: darkMode ? '0 4px 6px -1px rgba(0, 0, 0, 0.5)' : '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}>
                    <h3 style={{
                        marginTop: 0,
                        marginBottom: '1rem',
                        color: darkMode ? '#34d399' : '#059669',
                        textAlign: 'center'
                    }}>
                        Language Distribution
                    </h3>
                    <Plot
                        data={[{
                            type: 'bar',
                            x: languageChartData.map(([lang, _]) => lang),
                            y: languageChartData.map(([_, count]) => count),
                            marker: {
                                color: darkMode ? '#60a5fa' : '#3b82f6'
                            },
                            hovertemplate: '%{x}: %{y} files<extra></extra>'
                        }]}
                        layout={{
                            ...theme,
                            height: 300,
                            margin: { t: 20, b: 50, l: 50, r: 20 },
                            xaxis: {
                                tickangle: -45,
                                ...theme
                            },
                            yaxis: {
                                title: 'Files Count',
                                ...theme
                            }
                        }}
                        config={{ responsive: true, displayModeBar: false }}
                        style={{ width: '100%', height: '300px' }}
                    />
                </div>
            </div>

            {/* Vulnerability Types */}
            <div style={{
                background: theme.paper_bgcolor,
                padding: '1.5rem',
                borderRadius: '12px',
                border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                boxShadow: darkMode ? '0 4px 6px -1px rgba(0, 0, 0, 0.5)' : '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                marginBottom: '2rem'
            }}>
                <h3 style={{
                    marginTop: 0,
                    marginBottom: '1rem',
                    color: darkMode ? '#f87171' : '#dc2626',
                    textAlign: 'center'
                }}>
                    Vulnerability Types
                </h3>
                <Plot
                    data={[{
                        type: 'bar',
                        x: vulnTypeData.map(([type, _]) => type.length > 20 ? type.slice(0, 17) + '...' : type),
                        y: vulnTypeData.map(([_, count]) => count),
                        marker: {
                            color: darkMode ? '#f87171' : '#dc2626'
                        },
                        hovertemplate: '%{x}: %{y} occurrences<extra></extra>'
                    }]}
                    layout={{
                        ...theme,
                        height: 350,
                        margin: { t: 20, b: 80, l: 50, r: 20 },
                        xaxis: {
                            tickangle: -45,
                            ...theme
                        },
                        yaxis: {
                            title: 'Occurrences',
                            ...theme
                        }
                    }}
                    config={{ responsive: true, displayModeBar: false }}
                    style={{ width: '100%', height: '350px' }}
                />
            </div>

            {/* Summary Statistics */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                gap: '1rem'
            }}>
                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1rem',
                    borderRadius: '8px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    textAlign: 'center'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        fontWeight: 'bold',
                        color: darkMode ? '#60a5fa' : '#3b82f6',
                        marginBottom: '0.5rem'
                    }}>
                        {scanData.file_count || 0}
                    </div>
                    <div style={{ fontSize: '0.9rem', opacity: 0.8 }}>Files Scanned</div>
                </div>

                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1rem',
                    borderRadius: '8px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    textAlign: 'center'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        fontWeight: 'bold',
                        color: darkMode ? '#f87171' : '#dc2626',
                        marginBottom: '0.5rem'
                    }}>
                        {scanData.findings?.length || 0}
                    </div>
                    <div style={{ fontSize: '0.9rem', opacity: 0.8 }}>Vulnerabilities</div>
                </div>

                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1rem',
                    borderRadius: '8px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    textAlign: 'center'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        fontWeight: 'bold',
                        color: darkMode ? '#fbbf24' : '#d97706',
                        marginBottom: '0.5rem'
                    }}>
                        {severityBreakdown.CRITICAL || 0}
                    </div>
                    <div style={{ fontSize: '0.9rem', opacity: 0.8 }}>Critical Issues</div>
                </div>

                <div style={{
                    background: theme.paper_bgcolor,
                    padding: '1rem',
                    borderRadius: '8px',
                    border: `1px solid ${darkMode ? '#334155' : '#e2e8f0'}`,
                    textAlign: 'center'
                }}>
                    <div style={{
                        fontSize: '2rem',
                        fontWeight: 'bold',
                        color: darkMode ? '#34d399' : '#059669',
                        marginBottom: '0.5rem'
                    }}>
                        {Object.keys(languageData).length}
                    </div>
                    <div style={{ fontSize: '0.9rem', opacity: 0.8 }}>Languages</div>
                </div>
            </div>
        </div>
    );
};

export default VisualAnalytics;