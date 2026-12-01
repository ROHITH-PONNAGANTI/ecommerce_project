import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-dark px-4 shadow-sm">
      <Link className="navbar-brand fw-bold" to="/">
        WebStore
      </Link>
      <div className="ms-auto d-flex align-items-center">
        {user ? (
          <>
            <span className="text-white me-3">Welcome, {user.username}</span>
            {user.is_admin && (
              <Link to="/admin" className="btn btn-warning btn-sm me-2">
                Admin Dashboard
              </Link>
            )}
            <Link to="/orders" className="btn btn-outline-light btn-sm me-2">
              My Orders
            </Link>
            <Link to="/cart" className="btn btn-outline-light btn-sm me-2">
              Cart
            </Link>
            <button onClick={handleLogout} className="btn btn-danger btn-sm">
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn btn-outline-primary btn-sm me-2 text-white">
              Login
            </Link>
            <Link to="/register" className="btn btn-primary btn-sm">
              Register
            </Link>
          </>
        )}
      </div>
    </nav>
  );
}
