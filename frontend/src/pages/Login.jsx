import { useState, useContext } from 'react';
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
