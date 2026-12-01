import { useAuth } from '../context/AuthContext';

export default function AlertBanner() {
  const { alert, clearAlert } = useAuth();

  if (!alert) return null;

  return (
    <div className={`alert alert-${alert.type} alert-dismissible fade show`} role="alert">
      {alert.message}
      <button type="button" className="btn-close" onClick={clearAlert} aria-label="Close" />
    </div>
  );
}
