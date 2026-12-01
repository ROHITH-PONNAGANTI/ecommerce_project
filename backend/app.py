from flask import Flask, request, session, jsonify
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, supports_credentials=True, origins=["http://localhost:5173", "http://127.0.0.1:5173"])


def get_db_connection():
    return mysql.connector.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB']
    )


def serialize_product(p):
    return {
        "id": p["id"],
        "name": p["name"],
        "price": float(p["price"]),
        "stock": p["stock"],
    }


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"error": "Please log in first."}), 401
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"error": "Please log in first."}), 401
        if not session.get('is_admin'):
            return jsonify({"error": "Admin access required."}), 403
        return f(*args, **kwargs)
    return decorated_function


@app.route('/api/products', methods=['GET'])
def get_products():
    search_query = request.args.get('q', '')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if search_query:
        cursor.execute("SELECT * FROM products WHERE name LIKE %s", (f"%{search_query}%",))
    else:
        cursor.execute("SELECT * FROM products")

    products = [serialize_product(p) for p in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(products)


@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product_detail(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()

    if not product:
        return jsonify({"error": "Product not found."}), 404

    return jsonify(serialize_product(product))


@app.route('/api/me', methods=['GET'])
def get_current_user():
    if 'user_id' not in session:
        return jsonify({"user": None})
    return jsonify({
        "user": {
            "id": session['user_id'],
            "username": session['username'],
            "is_admin": bool(session.get('is_admin', False))
        }
    })


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    raw_password = data.get('password', '')

    if not username or not raw_password:
        return jsonify({"error": "Username and password are required."}), 400

    password = generate_password_hash(raw_password)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    is_admin = True if user_count == 0 else False

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, is_admin) VALUES (%s, %s, %s)",
            (username, password, is_admin)
        )
        conn.commit()
        return jsonify({"message": "Registration successful! Please login."}), 201
    except mysql.connector.Error:
        return jsonify({"error": "Username already exists."}), 409
    finally:
        cursor.close()
        conn.close()


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['is_admin'] = bool(user['is_admin'])
        return jsonify({
            "message": "Logged in successfully!",
            "user": {
                "id": user['id'],
                "username": user['username'],
                "is_admin": bool(user['is_admin'])
            }
        })

    return jsonify({"error": "Invalid credentials."}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."})


@app.route('/api/cart', methods=['GET'])
@login_required
def view_cart():
    cart = session.get('cart', {})
    if not cart:
        return jsonify({"items": [], "total": 0})

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    product_ids = list(cart.keys())
    format_strings = ','.join(['%s'] * len(product_ids))
    cursor.execute(f"SELECT * FROM products WHERE id IN ({format_strings})", tuple(product_ids))
    products = cursor.fetchall()
    cursor.close()
    conn.close()

    items = []
    total = 0.0
    for p in products:
        qty = cart[str(p['id'])]
        price = float(p['price'])
        subtotal = price * qty
        total += subtotal
        items.append({
            "product": serialize_product(p),
            "qty": qty,
            "subtotal": subtotal
        })

    return jsonify({"items": items, "total": total})


@app.route('/api/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = {}

    cart = session['cart']
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    session.modified = True
    return jsonify({"message": "Product added to cart."})


@app.route('/api/cart/update/<int:product_id>/<action>', methods=['POST'])
@login_required
def update_cart(product_id, action):
    if 'cart' in session:
        pid_str = str(product_id)
        if pid_str in session['cart']:
            if action == 'increase':
                session['cart'][pid_str] += 1
            elif action == 'decrease':
                session['cart'][pid_str] -= 1
                if session['cart'][pid_str] <= 0:
                    del session['cart'][pid_str]
            elif action == 'remove':
                del session['cart'][pid_str]
            session.modified = True
    return jsonify({"message": "Cart updated."})


@app.route('/api/checkout', methods=['POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        return jsonify({"error": "Your cart is empty."}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        total = 0.0
        for pid, qty in cart.items():
            cursor.execute("SELECT price, stock FROM products WHERE id = %s", (pid,))
            p = cursor.fetchone()
            if not p or p['stock'] < qty:
                return jsonify({"error": f"Insufficient stock for item ID {pid}"}), 400
            total += float(p['price']) * qty

        cursor.execute(
            "INSERT INTO orders (user_id, total) VALUES (%s, %s)",
            (session['user_id'], total)
        )
        order_id = cursor.lastrowid

        for pid, qty in cart.items():
            cursor.execute("SELECT price FROM products WHERE id = %s", (pid,))
            price = cursor.fetchone()['price']
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                (order_id, pid, qty, price)
            )
            cursor.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (qty, pid))

        conn.commit()
        session.pop('cart', None)
        return jsonify({"message": "Order completed successfully!", "order_id": order_id})
    except Exception:
        conn.rollback()
        return jsonify({"error": "Checkout error occurred."}), 500
    finally:
        cursor.close()
        conn.close()


@app.route('/api/orders', methods=['GET'])
@login_required
def orders():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM orders WHERE user_id = %s ORDER BY created_at DESC",
        (session['user_id'],)
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    user_orders = [
        {
            "id": o["id"],
            "user_id": o["user_id"],
            "total": float(o["total"]),
            "created_at": str(o["created_at"])
        }
        for o in rows
    ]
    return jsonify(user_orders)


@app.route('/api/admin/products', methods=['GET', 'POST'])
@admin_required
def admin_products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        data = request.get_json() or {}
        name = data.get('name', '').strip()
        price = data.get('price')
        stock = data.get('stock')

        if not name or price is None or stock is None:
            cursor.close()
            conn.close()
            return jsonify({"error": "Name, price, and stock are required."}), 400

        cursor.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)",
            (name, float(price), int(stock))
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "New product added successfully!"}), 201

    cursor.execute("SELECT * FROM products")
    products = [serialize_product(p) for p in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(products)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
