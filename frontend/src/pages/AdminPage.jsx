import { useEffect, useState } from 'react';
import { apiRequest } from '../api';
import { useAuth } from '../context/AuthContext';

export default function AdminPage() {
  const [products, setProducts] = useState([]);
  const [name, setName] = useState('');
  const [price, setPrice] = useState('');
  const [stock, setStock] = useState('');
  const { showAlert } = useAuth();

  const loadProducts = async () => {
    try {
      const data = await apiRequest('/api/admin/products');
      setProducts(data);
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  useEffect(() => {
    loadProducts();
  }, []);

  const handleAddProduct = async (e) => {
    e.preventDefault();
    try {
      const data = await apiRequest('/api/admin/products', {
        method: 'POST',
        body: JSON.stringify({ name, price, stock }),
      });
      showAlert(data.message, 'success');
      setName('');
      setPrice('');
      setStock('');
      loadProducts();
    } catch (err) {
      showAlert(err.message, 'danger');
    }
  };

  return (
    <>
      <h2 className="mb-4">Admin Inventory Dashboard</h2>
      <div className="card p-4 shadow-sm border-0 mb-4">
        <h5 className="mb-3">Add New Product</h5>
        <form onSubmit={handleAddProduct} className="row g-3">
          <div className="col-md-4">
            <input
              type="text"
              className="form-control"
              placeholder="Product Name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>
          <div className="col-md-3">
            <input
              type="number"
              step="0.01"
              className="form-control"
              placeholder="Price ($)"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              required
            />
          </div>
          <div className="col-md-3">
            <input
              type="number"
              className="form-control"
              placeholder="Stock Quantity"
              value={stock}
              onChange={(e) => setStock(e.target.value)}
              required
            />
          </div>
          <div className="col-md-2">
            <button type="submit" className="btn btn-dark w-100">
              Add Item
            </button>
          </div>
        </form>
      </div>

      <h4 className="mb-3">Current Inventory</h4>
      <ul className="list-group shadow-sm">
        {products.map((p) => (
          <li
            key={p.id}
            className="list-group-item d-flex justify-content-between align-items-center py-3"
          >
            <span>
              <strong>{p.name}</strong> - ${p.price.toFixed(2)}
            </span>
            <span className="badge bg-secondary">Stock: {p.stock}</span>
          </li>
        ))}
      </ul>
    </>
  );
}
