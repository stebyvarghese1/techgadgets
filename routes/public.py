from flask import Blueprint, jsonify, current_app
from db import get_db
from bson import ObjectId

bp = Blueprint('public_bp', __name__)

@bp.get('/products')
def products():
    db = get_db(current_app)
    items = []
    cat_map = {c['_id']: c['name'] for c in db.categories.find()}
    for p in db.products.find().limit(50):
        cat_name = cat_map.get(p.get('category_id')) if p.get('category_id') else None
        items.append({
            'id': str(p['_id']), 
            'title': p.get('title'), 
            'price': p.get('price'), 
            'image_url': p.get('image_url'), 
            'category_id': str(p.get('category_id')) if p.get('category_id') else None,
            'category_name': cat_name
        })
    return jsonify(items)

@bp.get('/products/<id>')
def product_by_id(id):
    db = get_db(current_app)
    try:
        oid = ObjectId(id)
    except:
        return jsonify({'error': 'invalid'}), 400
    p = db.products.find_one({'_id': oid})
    if not p:
        return jsonify({'error': 'not_found'}), 404
    r = {
        'id': str(p['_id']),
        'title': p.get('title'),
        'price': p.get('price'),
        'image_url': p.get('image_url'),
        'images': p.get('images', []),
        'description': p.get('description'),
        'specs': p.get('specs', []),
        'category_id': str(p.get('category_id')) if p.get('category_id') else None
    }
    return jsonify(r)

@bp.get('/categories')
def categories():
    db = get_db(current_app)
    items = []
    for c in db.categories.find().limit(100):
        items.append({'id': str(c['_id']), 'name': c.get('name')})
    return jsonify(items)
