from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def get_db_connection():
    return mysql.connector.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB']
    )

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash("Admin access required.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    search_query = request.args.get('q', '')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if search_query:
        cursor.execute("SELECT * FROM products WHERE name LIKE %s", (f"%{search_query}%",))
    else:
        cursor.execute("SELECT * FROM products")
        
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', products=products, search_query=search_query)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for('index'))
        
    return render_template('product.html', product=product)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        is_admin = True if user_count == 0 else False
        
        try:
            cursor.execute("INSERT INTO users (username, password_hash, is_admin) VALUES (%s, %s, %s)", 
                           (username, password, is_admin))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except mysql.connector.Error:
            flash("Username already exists.", "danger")
        finally:
            cursor.close()
            conn.close()
    return render_template('login.html', mode='register')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            flash("Logged in successfully!", "success")
            return redirect(url_for('index'))
        flash("Invalid credentials.", "danger")
    return render_template('login.html', mode='login')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for('index'))

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'user_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('login'))
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    session.modified = True
    flash("Product added to cart.", "success")
    return redirect(request.referrer or url_for('index'))

@app.route('/update_cart/<int:product_id>/<action>')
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
    return redirect(url_for('view_cart'))

@app.route('/cart')
def view_cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cart = session.get('cart', {})
    if not cart:
        return render_template('cart.html', items=[], total=0)
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    product_ids = list(cart.keys())
    format_strings = ','.join(['%s'] * len(product_ids))
    cursor.execute(f"SELECT * FROM products WHERE id IN ({format_strings})", tuple(product_ids))
    products = cursor.fetchall()
    
    items = []
    total = 0
    for p in products:
        qty = cart[str(p['id'])]
        subtotal = float(p['price']) * qty
        total += subtotal
        items.append({'product': p, 'qty': qty, 'subtotal': subtotal})
        
    cursor.close()
    conn.close()
    return render_template('cart.html', items=items, total=total)

@app.route('/checkout', methods=['POST'])
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cart = session.get('cart', {})
    if not cart:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        total = 0
        for pid, qty in cart.items():
            cursor.execute("SELECT price, stock FROM products WHERE id = %s", (pid,))
            p = cursor.fetchone()
            if not p or p['stock'] < qty:
                flash(f"Insufficient stock for item ID {pid}", "danger")
                return redirect(url_for('view_cart'))
            total += float(p['price']) * qty
            
        cursor.execute("INSERT INTO orders (user_id, total) VALUES (%s, %s)", (session['user_id'], total))
        order_id = cursor.lastrowid
        
        for pid, qty in cart.items():
            cursor.execute("SELECT price FROM products WHERE id = %s", (pid,))
            price = cursor.fetchone()['price']
            cursor.execute("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                           (order_id, pid, qty, price))
            cursor.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (qty, pid))
            
        conn.commit()
        session.pop('cart', None)
        flash("Order completed successfully!", "success")
    except Exception:
        conn.rollback()
        flash("Checkout error occurred.", "danger")
    finally:
        cursor.close()
        conn.close()
        
    return redirect(url_for('orders'))

@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders WHERE user_id = %s ORDER BY created_at DESC", (session['user_id'],))
    user_orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('orders.html', orders=user_orders)

@app.route('/admin', methods=['GET', 'POST'])
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        stock = request.form['stock']
        cursor.execute("INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)", (name, price, stock))
        conn.commit()
        flash("New product added successfully!", "success")
        return redirect(url_for('admin_dashboard'))
        
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin.html', products=products)

if __name__ == '__main__':
    app.run(debug=True)