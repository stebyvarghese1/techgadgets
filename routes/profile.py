from datetime import datetime

from bson import ObjectId
from flask import Blueprint, jsonify, request, session, current_app

from db import get_db

bp = Blueprint('profile_bp', __name__)


def _get_object_id(value):
    try:
        return ObjectId(value)
    except Exception:
        return None


def build_profile_payload(db, uid):
    payload = {
        'name': '',
        'email': '',
        'phone': '',
        'member_since': '',
        'address': {
            'name': '',
            'street': '',
            'city': '',
            'zip': ''
        },
        'orders': [],
        'wishlist': []
    }
    oid = _get_object_id(uid)
    if not oid:
        return payload
    user = db.users.find_one({'_id': oid})
    if not user:
        return payload
    created_at = user.get('created_at')
    if isinstance(created_at, datetime):
        member_since = created_at.strftime('%b %d, %Y')
    else:
        member_since = ''
    address = user.get('address') or {}
    payload.update({
        'name': user.get('name', ''),
        'email': user.get('email', ''),
        'phone': user.get('phone', ''),
        'member_since': member_since,
        'address': {
            'name': address.get('name', ''),
            'street': address.get('street', ''),
            'city': address.get('city', ''),
            'zip': address.get('zip', '')
        }
    })

    orders = []
    for order in db.orders.find({'user_id': uid}).sort('created_at', -1).limit(5):
        created = order.get('created_at')
        if isinstance(created, datetime):
            date_str = created.strftime('%b %d, %Y')
        else:
            date_str = ''
        total = 0.0
        for item in order.get('items', []):
            price = item.get('price')
            qty = item.get('quantity', 1) or 1
            try:
                total += float(price) * float(qty)
            except (TypeError, ValueError):
                continue
        total_str = f"₹{total:,.2f}" if total else ''
        orders.append({
            'id': order.get('order_id') or str(order.get('_id')),
            'date': date_str,
            'status': order.get('status', 'processing').title(),
            'total': total_str
        })
    payload['orders'] = orders

    wishlist_items = []
    wl = db.wishlist.find_one({'user_id': uid}) or {}
    item_ids = wl.get('items', [])
    if item_ids:
        object_ids = []
        for item_id in item_ids:
            oid = _get_object_id(item_id)
            if oid:
                object_ids.append(oid)
        if object_ids:
            for product in db.products.find({'_id': {'$in': object_ids}}):
                wishlist_items.append({
                    'id': str(product['_id']),
                    'title': product.get('title', ''),
                    'price': product.get('price', ''),
                    'category': product.get('category') or product.get('category_name') or 'Product'
                })
    payload['wishlist'] = wishlist_items
    return payload


@bp.get('/profile')
def get_profile():
    uid = session.get('user_id')
    if not uid:
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    payload = build_profile_payload(db, uid)
    return jsonify(payload)


@bp.put('/profile')
def update_profile():
    uid = session.get('user_id')
    if not uid:
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    oid = _get_object_id(uid)
    if not oid:
        return jsonify({'error': 'invalid_user'}), 400
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    phone = (data.get('phone') or '').strip()
    if not name or not email:
        return jsonify({'error': 'invalid'}), 400
    existing = db.users.find_one({'email': email, '_id': {'$ne': oid}})
    if existing:
        return jsonify({'error': 'email_exists'}), 409
    update_doc = {
        'name': name,
        'email': email,
        'phone': phone
    }
    db.users.update_one({'_id': oid}, {'$set': update_doc})
    payload = build_profile_payload(db, uid)
    return jsonify({'ok': True, 'profile': payload})


@bp.put('/profile/address')
def update_address():
    uid = session.get('user_id')
    if not uid:
        return jsonify({'error': 'unauthorized'}), 401
    db = get_db(current_app)
    oid = _get_object_id(uid)
    if not oid:
        return jsonify({'error': 'invalid_user'}), 400
    data = request.get_json() or {}
    address = {
        'name': (data.get('name') or '').strip(),
        'street': (data.get('street') or '').strip(),
        'city': (data.get('city') or '').strip(),
        'zip': (data.get('zip') or '').strip()
    }
    db.users.update_one({'_id': oid}, {'$set': {'address': address}})
    payload = build_profile_payload(db, uid)
    return jsonify({'ok': True, 'address': payload.get('address'), 'profile': payload})
