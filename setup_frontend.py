import os

def create_frontend_files():
    # Define paths
    root_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_src = os.path.join(root_dir, "frontend", "src")
    
    # Ensure directories exist
    os.makedirs(os.path.join(frontend_src, "context"), exist_ok=True)
    os.makedirs(os.path.join(frontend_src, "components"), exist_ok=True)
    os.makedirs(os.path.join(frontend_src, "pages"), exist_ok=True)

    # 1. AuthContext.jsx
    auth_context_code = r"""import { createContext, useState, useEffect } from 'react';
import axios from 'axios';
import { jwtDecode } from "jwt-decode";

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [user, setUser] = useState(null);

    useEffect(() => {
        if (token) {
            try {
                const decoded = jwtDecode(token);
                setUser(decoded.sub); // 'sub' is the identity (username)
                axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
            } catch (e) {
                logout();
            }
        }
    }, [token]);

    const login = async (username, password) => {
        try {
            const res = await axios.post('http://127.0.0.1:5001/auth/login', { username, password });
            const newToken = res.data.access_token;
            localStorage.setItem('token', newToken);
            setToken(newToken);
            return true;
        } catch (error) {
            return false;
        }
    };

    const logout = () => {
        localStorage.removeItem('token');
        setToken(null);
        setUser(null);
        delete axios.defaults.headers.common['Authorization'];
    };

    return (
        <AuthContext.Provider value={{ token, user, login, logout }}>
            {children}
        </AuthContext.Provider>
    );
};
"""
    with open(os.path.join(frontend_src, "context", "AuthContext.jsx"), "w") as f:
        f.write(auth_context_code)

    # 2. ProtectedRoute.jsx
    protected_route_code = r"""import { useContext } from 'react';
import { Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const ProtectedRoute = ({ children }) => {
    const { token } = useContext(AuthContext);

    if (!token) {
        return <Navigate to="/login" replace />;
    }

    return children;
};

export default ProtectedRoute;
"""
    with open(os.path.join(frontend_src, "components", "ProtectedRoute.jsx"), "w") as f:
        f.write(protected_route_code)

    # 3. Login.jsx
    login_code = r"""import { useState, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

const Login = () => {
    const [creds, setCreds] = useState({ username: '', password: '' });
    const [error, setError] = useState('');
    const { login } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        const success = await login(creds.username, creds.password);
        if (success) {
            navigate('/dashboard');
        } else {
            setError('Access Denied: Invalid Credentials');
        }
    };

    return (
        <div style={{ 
            height: '100vh', 
            background: '#0d1117', 
            display: 'flex', 
            justifyContent: 'center', 
            alignItems: 'center',
            color: '#00ff41',
            fontFamily: 'monospace'
        }}>
            <div style={{ border: '1px solid #30363d', padding: '2rem', borderRadius: '8px', width: '300px' }}>
                <h2 style={{ textAlign: 'center' }}>VulnSight v1.0</h2>
                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <input 
                        type="text" 
                        placeholder="Username" 
                        onChange={(e) => setCreds({...creds, username: e.target.value})}
                        style={{ background: '#0d1117', border: '1px solid #30363d', color: 'white', padding: '10px' }}
                    />
                    <input 
                        type="password" 
                        placeholder="Password" 
                        onChange={(e) => setCreds({...creds, password: e.target.value})}
                        style={{ background: '#0d1117', border: '1px solid #30363d', color: 'white', padding: '10px' }}
                    />
                    <button type="submit" style={{ background: '#238636', color: 'white', border: 'none', padding: '10px', cursor: 'pointer' }}>
                        AUTHENTICATE
                    </button>
                </form>
                {error && <p style={{ color: 'red', textAlign: 'center', marginTop: '1rem' }}>{error}</p>}
            </div>
        </div>
    );
};

export default Login;
"""
    with open(os.path.join(frontend_src, "pages", "Login.jsx"), "w") as f:
        f.write(login_code)

    # 4. Dashboard.jsx (Ensure it's in pages)
    dashboard_code = r"""import { useState, useContext } from 'react';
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
                <h1 style={{ color: '#00ff41', margin: 0 }}>VulnSight :: Mission Control</h1>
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
"""
    with open(os.path.join(frontend_src, "pages", "Dashboard.jsx"), "w") as f:
        f.write(dashboard_code)

    # 5. App.jsx
    app_code = r"""import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          {/* Protected Routes */}
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          } />

          {/* Redirect root to dashboard (which will redirect to login if needed) */}
          <Route path="/" element={<Navigate to="/dashboard" />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
"""
    with open(os.path.join(frontend_src, "App.jsx"), "w") as f:
        f.write(app_code)

    print("✅ Frontend files created successfully!")

if __name__ == "__main__":
    create_frontend_files()