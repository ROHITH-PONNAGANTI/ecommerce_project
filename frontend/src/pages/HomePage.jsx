import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { apiRequest } from '../api';
import { useAuth } from '../context/AuthContext';

export default function HomePage() {
  const [products, setProducts] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const { user, showAlert } = useAuth();
  const navigate = useNavigate();

  const fetchProducts = async (query = '') => {
    try {
      const url = query
        ? `/api/products?q=${encodeURIComponent(query)}`
        : '/api/products';
      const data = await apiRequest(url);
      setProducts(data);
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchProducts(searchQuery);
  };

  const handleAddToCart = async (productId) => {
    if (!user) {
      showAlert('Please log in first.', 'warning');
      navigate('/login');
      return;
    }
    try {
      const data = await apiRequest(`/api/cart/add/${productId}`, { method: 'POST' });
      showAlert(data.message, 'success');
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>Available Inventory</h2>
        <form onSubmit={handleSearch} className="d-flex" style={{ width: '300px' }}>
          <input
            type="text"
            className="form-control me-2"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <button type="submit" className="btn btn-dark">
            Search
          </button>
        </form>
      </div>

      <div className="row">
        {products.length > 0 ? (
          products.map((p) => (
            <div key={p.id} className="col-md-3 mb-4">
              <div className="card h-100 shadow-sm border-0">
                <div className="card-body d-flex flex-column">
                  <h5 className="card-title fw-bold">
                    <Link to={`/product/${p.id}`} className="text-dark text-decoration-none">
                      {p.name}
                    </Link>
                  </h5>
                  <p className="card-text text-success fs-5 fw-semibold">
                    ${p.price.toFixed(2)}
                  </p>
                  <p className="text-muted small">In Stock: {p.stock}</p>
                  <button
                    onClick={() => handleAddToCart(p.id)}
                    className="btn btn-dark w-100 mt-auto"
                  >
                    Add to Cart
                  </button>
                </div>
              </div>
            </div>
          ))
        ) : (
          <p className="text-muted">No products found matching your search.</p>
        )}
      </div>
    </>
  );
}
