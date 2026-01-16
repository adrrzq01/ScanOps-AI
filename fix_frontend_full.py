import os

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    print(f"✅ Created: {path}")

def fix_frontend():
    base = "/home/testuser/VulnSight_Project/frontend"
    src = os.path.join(base, "src")

    # 1. App.jsx (The immediate fix for your error)
    write_file(os.path.join(src, "App.jsx"), r'''import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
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
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          } />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
''')

    # 2. main.jsx (Entry point)
    write_file(os.path.join(src, "main.jsx"), r'''import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
''')

    # 3. index.html (Vite Entry)
    write_file(os.path.join(base, "index.html"), r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ScanOps AI</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
''')

    # 4. AuthContext.jsx
    write_file(os.path.join(src, "context", "AuthContext.jsx"), r'''import { createContext, useState, useEffect } from 'react';
import axios from 'axios';

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('token'));

    useEffect(() => {
        if (token) {
            setUser("Admin"); 
            axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        }
    }, [token]);

    const login = async (username, password) => {
        try {
            const res = await axios.post('http://127.0.0.1:5001/auth/login', { username, password });
            const newToken = res.data.access_token;
            setToken(newToken);
            localStorage.setItem('token', newToken);
            setUser(username);
            return true;
        } catch (err) {
            console.error(err);
            return false;
        }
    };

    const logout = () => {
        setToken(null);
        setUser(null);
        localStorage.removeItem('token');
        delete axios.defaults.headers.common['Authorization'];
    };

    return (
        <AuthContext.Provider value={{ user, login, logout, token }}>
            {children}
        </AuthContext.Provider>
    );
};
''')

    # 5. Login.jsx
    write_file(os.path.join(src, "pages", "Login.jsx"), r'''import { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const Login = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const { login } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        const success = await login(username, password);
        if (success) {
            navigate('/dashboard');
        } else {
            alert('Login failed');
        }
    };

    return (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', background: '#0d1117', color: '#c9d1d9', fontFamily: 'monospace' }}>
            <form onSubmit={handleSubmit} style={{ padding: '2rem', border: '1px solid #30363d', borderRadius: '6px', width: '300px' }}>
                <h2 style={{ textAlign: 'center', color: '#ff4444' }}>ScanOps AI</h2>
                <div style={{ marginBottom: '1rem' }}>
                    <label>Username:</label><br/>
                    <input type="text" value={username} onChange={(e) => setUsername(e.target.value)} style={{ width: '100%', padding: '8px', background: '#0d1117', border: '1px solid #30363d', color: 'white' }} />
                </div>
                <div style={{ marginBottom: '1rem' }}>
                    <label>Password:</label><br/>
                    <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: '100%', padding: '8px', background: '#0d1117', border: '1px solid #30363d', color: 'white' }} />
                </div>
                <button type="submit" style={{ width: '100%', padding: '10px', background: '#238636', color: 'white', border: 'none', cursor: 'pointer' }}>LOGIN</button>
            </form>
        </div>
    );
};
export default Login;
''')

    # 6. ProtectedRoute.jsx
    write_file(os.path.join(src, "components", "ProtectedRoute.jsx"), r'''import { useContext } from 'react';
import { Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const ProtectedRoute = ({ children }) => {
    const { token } = useContext(AuthContext);
    if (!token) return <Navigate to="/login" replace />;
    return children;
};
export default ProtectedRoute;
''')

if __name__ == "__main__":
    fix_frontend()