import { createContext, useContext, useEffect, useState } from 'react';
import { apiRequest } from '../api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [alert, setAlert] = useState(null);

  const showAlert = (message, type = 'info') => {
    setAlert({ message, type });
  };

  const clearAlert = () => setAlert(null);

  useEffect(() => {
    apiRequest('/api/me')
      .then((data) => setUser(data.user))
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  const login = async (username, password) => {
    const data = await apiRequest('/api/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    setUser(data.user);
    showAlert(data.message, 'success');
    return data.user;
  };

  const register = async (username, password) => {
    const data = await apiRequest('/api/register', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    showAlert(data.message, 'success');
  };

  const logout = async () => {
    const data = await apiRequest('/api/logout', { method: 'POST' });
    setUser(null);
    showAlert(data.message, 'info');
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, alert, showAlert, clearAlert, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
