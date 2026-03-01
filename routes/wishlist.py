from flask import Blueprint, jsonify, request, session, current_app
from db import get_db
from bson import ObjectId

bp = Blueprint('wishlist_bp', __name__)

def ensure_auth():
    if not session.get('user_id'):
        return False
    return True

@bp.get('/wishlist')
def get_wishlist():
    if not ensure_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    uid = session['user_id']
    wl = db.wishlist.find_one({'user_id': uid}) or {'items': []}
    ids = wl.get('items', [])
    products = []
    if ids:
        oids = []
        for i in ids:
            try:
                oids.append(ObjectId(i))
            except:
                pass
        for p in db.products.find({'_id': {'$in': oids}}):
            products.append({'id': str(p['_id']), 'title': p.get('title'), 'price': p.get('price'), 'image_url': p.get('image_url')})
    return jsonify({'items': ids, 'products': products})

@bp.post('/wishlist/add')
def add_wishlist():
    if not ensure_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    uid = session['user_id']
    data = request.get_json() or {}
    pid = data.get('product_id')
    if not pid:
        return jsonify({'error': 'invalid'}), 400
    db.wishlist.update_one({'user_id': uid}, {'$addToSet': {'items': pid}, '$set': {}}, upsert=True)
    wl = db.wishlist.find_one({'user_id': uid})
    return jsonify({'items': wl.get('items', [])})

@bp.post('/wishlist/remove')
def remove_wishlist():
    if not ensure_auth():
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    uid = session['user_id']
    data = request.get_json() or {}
    pid = data.get('product_id')
    if not pid:
        return jsonify({'error': 'invalid'}), 400
    db.wishlist.update_one({'user_id': uid}, {'$pull': {'items': pid}})
    wl = db.wishlist.find_one({'user_id': uid}) or {'items': []}
    return jsonify({'items': wl.get('items', [])})
