import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiRequest } from '../api';
import { useAuth } from '../context/AuthContext';

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const { showAlert } = useAuth();

  useEffect(() => {
    apiRequest('/api/orders')
      .then(setOrders)
      .catch((err) => showAlert(err.message, 'danger'));
  }, []);

  return (
    <>
      <h2 className="mb-4">Order History</h2>
      {orders.length > 0 ? (
        orders.map((order) => (
          <div key={order.id} className="card mb-3 shadow-sm border-0">
            <div className="card-body d-flex justify-content-between align-items-center">
              <div>
                <h5 className="fw-bold mb-1">Order #{order.id}</h5>
                <p className="text-muted small mb-0">Placed on: {order.created_at}</p>
              </div>
              <span className="fs-5 fw-bold text-success">${order.total.toFixed(2)}</span>
            </div>
          </div>
        ))
      ) : (
        <div className="text-center py-5 bg-white rounded shadow-sm">
          <p className="text-muted fs-5">You haven't placed any orders yet.</p>
          <Link to="/" className="btn btn-dark">
            Start Shopping
          </Link>
        </div>
      )}
    </>
  );
}
