import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { apiRequest } from '../api';
import { useAuth } from '../context/AuthContext';

export default function ProductDetailPage() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const { user, showAlert } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    apiRequest(`/api/products/${id}`)
      .then(setProduct)
      .catch((err) => {
        showAlert(err.message, 'danger');
        navigate('/');
      });
  }, [id]);

  const handleAddToCart = async () => {
    if (!user) {
      showAlert('Please log in first.', 'warning');
      navigate('/login');
      return;
    }
    try {
      const data = await apiRequest(`/api/cart/add/${id}`, { method: 'POST' });
      showAlert(data.message, 'success');
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  if (!product) return <p className="text-muted">Loading product...</p>;

  return (
    <div className="row justify-content-center">
      <div className="col-md-6">
        <div className="card shadow-sm border-0 p-4">
          <h2 className="fw-bold mb-3">{product.name}</h2>
          <p className="text-success fs-3 fw-semibold">${product.price.toFixed(2)}</p>
          <p className="text-muted">
            Available Stock: <strong>{product.stock} units</strong>
          </p>
          <hr className="my-3" />
          <p className="text-secondary">
            This is a high-performance verified hardware item ready for deployment.
            Fully certified for standard engineering workstations.
          </p>

          <button onClick={handleAddToCart} className="btn btn-dark btn-lg w-100 mt-3">
            Add to Cart
          </button>
          <Link to="/" className="btn btn-outline-secondary mt-2">
            Back to Catalog
          </Link>
        </div>
      </div>
    </div>
  );
}
