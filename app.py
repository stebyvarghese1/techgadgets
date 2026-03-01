import os
from datetime import datetime
from bson import ObjectId
from dotenv import load_dotenv
from flask import Flask, render_template, session, redirect, request
from routes.auth import bp as auth_bp
from routes.public import bp as public_bp
from routes.wishlist import bp as wishlist_bp
from routes.cart import bp as cart_bp
from routes.profile import bp as profile_bp, build_profile_payload
from routes.admin import bp as admin_bp
from db import get_db

load_dotenv()
app = Flask(__name__, template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-me')
app.config['MONGO_URI'] = os.environ.get('MONGO_URI', 'mongodb://localhost:27017')
app.config['MONGO_DB'] = os.environ.get('MONGO_DB', 'tech_gadgets')

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(public_bp, url_prefix='/api')
app.register_blueprint(wishlist_bp, url_prefix='/api')
app.register_blueprint(cart_bp, url_prefix='/api')
app.register_blueprint(profile_bp, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/admin/api')

@app.context_processor
def inject_counts():
    db = get_db(app)
    count = 0
    uid = session.get('user_id')
    if uid:
        wl = db.wishlist.find_one({'user_id': uid})
        if wl and wl.get('items'):
            count = len(wl['items'])
    return {'wishlist_count': count, 'user_logged_in': bool(uid)}

@app.route('/')
def home_page():
    db = get_db(app)
    # Fetch one featured product for the hero section server-side
    # Sort by _id desc to get the newest product
    featured = db.products.find_one(sort=[('_id', -1)])
    featured_product = None
    if featured:
        featured_product = {
            'id': str(featured['_id']),
            'title': featured.get('title'),
            'price': featured.get('price'),
            'image_url': featured.get('image_url'),
            'description': featured.get('description'),
            'category_name': 'Gadget' # Default
        }
        if featured.get('category_id'):
            cat = db.categories.find_one({'_id': featured['category_id']})
            if cat:
                featured_product['category_name'] = cat.get('name')

    # Fetch categories for the home page
    categories = []
    for c in db.categories.find().limit(3):
        categories.append({'id': str(c['_id']), 'name': c.get('name')})

    # Fetch trending products (just latest 4 for now)
    trending_products = []
    # If we have a featured product, exclude it from trending to avoid duplication if desired, 
    # but for simplicity/speed, we'll just grab top 4.
    for p in db.products.find().limit(4):
        trending_products.append({
            'id': str(p['_id']),
            'title': p.get('title'),
            'price': p.get('price'),
            'image_url': p.get('image_url'),
            'category_name': 'Gadget' # Simplified for speed
        })
        # Optimization: If we wanted category names, we'd map them, but let's keep it fast.
        if p.get('category_id'):
             # We could do a lookup, but let's see if we can skip it or do a quick one.
             # For 'quick', let's just leave it or do a single bulk lookup if needed.
             # Let's do a quick individual lookup for these 4 items, it's negligible.
             cat = db.categories.find_one({'_id': p['category_id']})
             if cat:
                 trending_products[-1]['category_name'] = cat.get('name')

    return render_template('customer/home.html', featured_product=featured_product, categories=categories, trending_products=trending_products)

@app.route('/products')
def product_list_page():
    return render_template('customer/product_list.html')

@app.route('/products/<id>')
def product_details_page(id):
    db = get_db(app)
    try:
        oid = ObjectId(id)
    except:
        return render_template('404.html'), 404
    product = db.products.find_one({'_id': oid})
    if not product:
        return render_template('404.html'), 404
    
    if product.get('category_id'):
        cat = db.categories.find_one({'_id': product['category_id']})
        if cat:
            product['category_name'] = cat.get('name')
            
    return render_template('customer/product_details.html', product=product)

@app.route('/cart')
def cart_page():
    return render_template('customer/cart.html')

@app.route('/wishlist')
def wishlist_page():
    return render_template('customer/wishlist.html')

@app.route('/checkout')
def checkout_page():
    return render_template('customer/checkout.html')

@app.route('/order-confirmation')
def order_confirmation_page():
    return render_template('customer/order_confirmation.html')

@app.route('/login')
def login_page():
    return render_template('customer/login.html')

@app.route('/register')
def register_page():
    return render_template('customer/register.html')

@app.route('/profile')
def profile_page():
    profile = {}
    uid = session.get('user_id')
    if uid:
        db = get_db(app)
        profile = build_profile_payload(db, uid)
    return render_template('customer/profile.html', profile=profile)

@app.route('/admin/login')
def admin_login_page():
    if session.get('admin_id'):
        return redirect('/admin/dashboard')
    return render_template('admin/admin_login.html')


def _ensure_admin():
    if not session.get('admin_id'):
        return redirect('/admin/login')
    return None


@app.route('/admin')
def admin_root_page():
    if session.get('admin_id'):
        return redirect('/admin/dashboard')
    return redirect('/admin/login')


@app.route('/admin/dashboard')
def admin_dashboard_page():
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_dashboard.html')


@app.route('/admin/products')
def admin_products_page():
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_products.html')


@app.route('/admin/products/add')
def admin_add_product_page():
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_add_product.html')


@app.route('/admin/products/<id>/edit')
def admin_edit_product_page(id):
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_edit_product.html', product_id=id)


@app.route('/admin/categories')
def admin_categories_page():
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_categories.html')


@app.route('/admin/orders')
def admin_orders_page():
    guard = _ensure_admin()
    if guard:
        return guard
    return render_template('admin/admin_orders.html')

@app.route('/admin/settings')
def admin_settings_page():
    guard = _ensure_admin()
    if guard:
        return guard
    admin = {}
    admin_id = session.get('admin_id')
    if admin_id:
        db = get_db(app)
        admin_doc = db.admins.find_one({'_id': ObjectId(admin_id)})
        if admin_doc:
            admin['username'] = admin_doc.get('username', '')
    return render_template('admin/admin_settings.html', admin=admin)

app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', '0') in ['1', 'true', 'True']

@app.after_request
def add_header(response):
    if request.path.startswith('/admin'):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
    return response

if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'])
