import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { apiRequest } from '../api';
import { useAuth } from '../context/AuthContext';

export default function CartPage() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const { showAlert } = useAuth();
  const navigate = useNavigate();

  const loadCart = async () => {
    try {
      const data = await apiRequest('/api/cart');
      setItems(data.items);
      setTotal(data.total);
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  useEffect(() => {
    loadCart();
  }, []);

  const updateCart = async (productId, action) => {
    try {
      await apiRequest(`/api/cart/update/${productId}/${action}`, { method: 'POST' });
      loadCart();
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  const handleCheckout = async () => {
    try {
      const data = await apiRequest('/api/checkout', { method: 'POST' });
      showAlert(data.message, 'success');
      navigate('/orders');
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  return (
    <>
      <h2 className="mb-4">Your Shopping Cart</h2>
      {items.length > 0 ? (
        <>
          <div className="card shadow-sm border-0 mb-4">
            <ul className="list-group list-group-flush">
              {items.map((item) => (
                <li
                  key={item.product.id}
                  className="list-group-item d-flex justify-content-between align-items-center py-3"
                >
                  <div>
                    <h5 className="mb-1">{item.product.name}</h5>
                    <p className="text-muted mb-0">Price: ${item.product.price.toFixed(2)}</p>
                  </div>

                  <div className="d-flex align-items-center">
                    <button
                      onClick={() => updateCart(item.product.id, 'decrease')}
                      className="btn btn-sm btn-outline-secondary px-2 me-2"
                    >
                      -
                    </button>
                    <span className="fw-bold fs-5 px-2">{item.qty}</span>
                    <button
                      onClick={() => updateCart(item.product.id, 'increase')}
                      className="btn btn-sm btn-outline-secondary px-2 ms-2 me-4"
                    >
                      +
                    </button>

                    <span
                      className="fs-5 fw-bold me-4"
                      style={{ width: '90px', textAlign: 'right' }}
                    >
                      ${item.subtotal.toFixed(2)}
                    </span>

                    <button
                      onClick={() => updateCart(item.product.id, 'remove')}
                      className="btn btn-sm btn-danger"
                    >
                      Remove
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
          <div className="d-flex justify-content-between align-items-center bg-white p-4 shadow-sm rounded">
            <h3>Total: ${total.toFixed(2)}</h3>
            <button onClick={handleCheckout} className="btn btn-success btn-lg px-4">
              Complete Checkout
            </button>
          </div>
        </>
      ) : (
        <div className="text-center py-5 bg-white rounded shadow-sm">
          <p className="text-muted fs-5">Your cart is empty.</p>
          <Link to="/" className="btn btn-dark">
            Browse Products
          </Link>
        </div>
      )}
    </>
  );
}
