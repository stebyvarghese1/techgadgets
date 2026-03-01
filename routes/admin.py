from flask import Blueprint, jsonify, request, session, current_app
from db import get_db
from bson import ObjectId
import bcrypt
import os

bp = Blueprint('admin_bp', __name__)

def admin_auth():
    return bool(session.get('admin_id'))

@bp.post('/login')
def admin_login():
    db = get_db(current_app)
    data = request.get_json() or {}
    email = (data.get('email') or '').lower().strip()
    password = data.get('password') or ''
    if db.admins.count_documents({}) == 0:
        seed_email = (os.environ.get('ADMIN_EMAIL') or 'admin@local').lower().strip()
        seed_name = os.environ.get('ADMIN_NAME') or 'Admin'
        seed_password = os.environ.get('ADMIN_PASSWORD') or 'admin123'
        hashed = bcrypt.hashpw(seed_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        db.admins.insert_one({'email': seed_email, 'name': seed_name, 'password_hash': hashed})
    a = db.admins.find_one({'email': email})
    if not a:
        return jsonify({'error': 'invalid'}), 401
    if not bcrypt.checkpw(password.encode('utf-8'), a.get('password_hash', '').encode('utf-8')):
        return jsonify({'error': 'invalid'}), 401
    session['admin_id'] = str(a['_id'])
    return jsonify({'ok': True})

@bp.get('/me')
def admin_me():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    aid = session.get('admin_id')
    a = db.admins.find_one({'_id': ObjectId(aid)})
    if not a:
        return jsonify({'error': 'not_found'}), 404
    return jsonify({'id': str(a['_id']), 'email': a.get('email'), 'name': a.get('name')})

@bp.put('/me')
def admin_update_me():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    aid = session.get('admin_id')
    a = db.admins.find_one({'_id': ObjectId(aid)})
    if not a:
        return jsonify({'error': 'not_found'}), 404
    data = request.get_json() or {}
    update = {}
    if 'email' in data:
        new_email = (data.get('email') or '').lower().strip()
        if new_email:
            other = db.admins.find_one({'email': new_email, '_id': {'$ne': ObjectId(aid)}})
            if other:
                return jsonify({'error': 'email_exists'}), 409
            update['email'] = new_email
    if 'name' in data:
        update['name'] = data.get('name')
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    if new_password:
        if not current_password:
            return jsonify({'error': 'current_password_required'}), 400
        if not bcrypt.checkpw(current_password.encode('utf-8'), a.get('password_hash', '').encode('utf-8')):
            return jsonify({'error': 'invalid_current_password'}), 401
        hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        update['password_hash'] = hashed
    if update:
        db.admins.update_one({'_id': ObjectId(aid)}, {'$set': update})
    return jsonify({'ok': True})

@bp.get('/logout')
def admin_logout():
    session.pop('admin_id', None)
    return jsonify({'ok': True})

@bp.get('/orders')
def admin_orders():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    items = []
    for o in db.orders.find().sort('created_at', -1):
        items.append({'order_id': o.get('order_id'), 'user_id': o.get('user_id'), 'created_at': o.get('created_at').isoformat() if o.get('created_at') else None, 'status': o.get('status')})
    return jsonify(items)

@bp.get('/products')
def admin_products_list():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    items = []
    # Create a map of category id -> name
    cat_map = {c['_id']: c['name'] for c in db.categories.find()}
    
    for p in db.products.find():
        cat_name = cat_map.get(p.get('category_id')) if p.get('category_id') else None
        items.append({
            'id': str(p['_id']), 
            'title': p.get('title'), 
            'price': p.get('price'),
            'image_url': p.get('image_url'),
            'category_name': cat_name
        })
    return jsonify(items)

@bp.post('/products')
def admin_products_create():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    data = request.get_json() or {}
    title = data.get('title')
    price = data.get('price')
    description = data.get('description')
    image_url = data.get('image_url')
    category_id = data.get('category_id')
    specs = data.get('specs', [])
    images = data.get('images', []) or []
    if isinstance(images, str):
        images = [images]
    doc = {
        'title': title,
        'price': price,
        'description': description,
        'image_url': image_url,
        'images': images,
        'specs': specs
    }
    if category_id:
        try:
            doc['category_id'] = ObjectId(category_id)
        except:
            doc['category_id'] = None
    res = db.products.insert_one(doc)
    return jsonify({'id': str(res.inserted_id)}), 201

@bp.put('/products/<id>')
def admin_products_update(id):
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    try:
        oid = ObjectId(id)
    except:
        return jsonify({'error': 'invalid'}), 400
    data = request.get_json() or {}
    update = {}
    for k in ['title', 'price', 'description', 'image_url', 'specs', 'images']:
        if k in data:
            update[k] = data[k]
    if 'category_id' in data:
        try:
            update['category_id'] = ObjectId(data['category_id']) if data['category_id'] else None
        except:
            update['category_id'] = None
    db.products.update_one({'_id': oid}, {'$set': update})
    return jsonify({'ok': True})

@bp.delete('/products/<id>')
def admin_products_delete(id):
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    try:
        oid = ObjectId(id)
    except:
        return jsonify({'error': 'invalid'}), 400
    db.products.delete_one({'_id': oid})
    return jsonify({'ok': True})

@bp.get('/categories')
def admin_categories_list():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    items = []
    for c in db.categories.find():
        items.append({'id': str(c['_id']), 'name': c.get('name')})
    return jsonify(items)

@bp.post('/categories')
def admin_categories_create():
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    data = request.get_json() or {}
    name = data.get('name')
    res = db.categories.insert_one({'name': name})
    return jsonify({'id': str(res.inserted_id)}), 201

@bp.put('/categories/<id>')
def admin_categories_update(id):
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    try:
        oid = ObjectId(id)
    except:
        return jsonify({'error': 'invalid'}), 400
    data = request.get_json() or {}
    db.categories.update_one({'_id': oid}, {'$set': {'name': data.get('name')}})
    return jsonify({'ok': True})

@bp.delete('/categories/<id>')
def admin_categories_delete(id):
    if not admin_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    try:
        oid = ObjectId(id)
    except:
        return jsonify({'error': 'invalid'}), 400
    db.categories.delete_one({'_id': oid})
    return jsonify({'ok': True})
