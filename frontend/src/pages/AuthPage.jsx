import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function AuthPage({ mode }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const { login, register, showAlert } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (mode === 'register') {
        await register(username, password);
        setUsername('');
        setPassword('');
        navigate('/login');
      } else {
        await login(username, password);
        navigate('/');
      }
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  return (
    <div className="row justify-content-center">
      <div className="col-md-5">
        <div className="card shadow-sm border-0 p-4">
          <h3 className="mb-4 text-center">
            {mode === 'register' ? 'Create an Account' : 'User Login'}
          </h3>
          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label">Username</label>
              <input
                type="text"
                className="form-control"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>
            <div className="mb-3">
              <label className="form-label">Password</label>
              <input
                type="password"
                className="form-control"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary w-100 py-2">
              {mode === 'register' ? 'Register' : 'Login'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
