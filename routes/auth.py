from flask import Blueprint, request, jsonify, session, current_app
from db import get_db
import bcrypt
from datetime import datetime

bp = Blueprint('auth_bp', __name__)

@bp.post('/register')
def register():
    db = get_db(current_app)
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').lower().strip()
    password = data.get('password')
    if not name or not email or not password:
        return jsonify({'error': 'invalid'}), 400
    if db.users.find_one({'email': email}):
        return jsonify({'error': 'exists'}), 409
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    res = db.users.insert_one({'name': name, 'email': email, 'password_hash': hashed, 'created_at': datetime.utcnow()})
    session['user_id'] = str(res.inserted_id)
    return jsonify({'ok': True})

@bp.post('/login')
def login():
    db = get_db(current_app)
    data = request.get_json() or {}
    email = (data.get('email') or '').lower().strip()
    password = data.get('password') or ''
    u = db.users.find_one({'email': email})
    if not u:
        return jsonify({'error': 'invalid'}), 401
    if not bcrypt.checkpw(password.encode('utf-8'), u.get('password_hash', '').encode('utf-8')):
        return jsonify({'error': 'invalid'}), 401
    session['user_id'] = str(u['_id'])
    return jsonify({'ok': True})

@bp.get('/logout')
def logout():
    session.pop('user_id', None)
    return jsonify({'ok': True})
