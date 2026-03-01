from flask import Blueprint, jsonify, request, session, current_app
from db import get_db
from bson import ObjectId
from uuid import uuid4
from datetime import datetime

bp = Blueprint('cart_bp', __name__)

@bp.post('/cart/checkout')
def checkout():
    if not session.get('user_id'):
        return jsonify({'error': 'unauthorized'}), 401
    uid = session['user_id']
    db = get_db(current_app)
    user = db.users.find_one({'_id': ObjectId(uid)})
    if not user:
        return jsonify({'error': 'user_not_found'}), 404

    # Check profile completeness
    address = user.get('address', {})
    if not user.get('name') or not user.get('phone') or not address.get('street') or not address.get('city') or not address.get('zip'):
        return jsonify({'error': 'profile_incomplete', 'message': 'Please complete your profile to place an order.'}), 400

    data = request.get_json() or {}
    items = data.get('items', [])
    
    # Calculate total for the order record
    total = 0.0
    for item in items:
        try:
            price = float(str(item.get('price', '0')).replace('₹', '').replace(',', '').strip())
            qty = int(item.get('quantity', 1))
            total += price * qty
        except:
            pass

    oid = uuid4().hex
    db.orders.insert_one({
        'order_id': oid, 
        'user_id': uid, 
        'items': items, 
        'total': total,
        'created_at': datetime.utcnow(), 
        'status': 'confirmed'
    })
    return jsonify({'order_id': oid})

@bp.get('/orders/<order_id>')
def get_order(order_id):
    db = get_db(current_app)
    order = db.orders.find_one({'order_id': order_id})
    if not order:
        return jsonify({'error': 'not_found'}), 404
    
    # If user is logged in, ensure they own the order
    if session.get('user_id') and order.get('user_id') != session['user_id']:
        return jsonify({'error': 'unauthorized'}), 403
        
    return jsonify({
        'order_id': order.get('order_id'),
        'items': order.get('items', []),
        'total': order.get('total'),
        'status': order.get('status')
    })
