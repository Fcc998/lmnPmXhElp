from flask import Blueprint, request, jsonify
from bson import ObjectId
from main import db
from models import User
from datetime import datetime
import hashlib

bp = Blueprint('users', __name__, url_prefix='/api/users')

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@bp.route('/register', methods=['POST'])
def register():
    data = request.json
    
    if db.users.find_one({'username': data['username']}):
        return jsonify({'error': 'Username already exists'}), 400
    
    if db.users.find_one({'email': data['email']}):
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password=hash_password(data['password']),
        role=data.get('role', 'user')
    )
    
    db.users.insert_one(user.to_dict())
    return jsonify({'message': 'User registered successfully', 'user_id': str(user._id)}), 201

@bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user_data = db.users.find_one({
        'username': data['username'],
        'password': hash_password(data['password'])
    })
    
    if not user_data:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    db.users.update_one(
        {'_id': user_data['_id']},
        {'$set': {'last_login': datetime.now()}}
    )
    
    return jsonify({
        'message': 'Login successful',
        'user_id': str(user_data['_id']),
        'username': user_data['username'],
        'role': user_data['role']
    }), 200

@bp.route('/<user_id>', methods=['GET'])
def get_user(user_id):
    user_data = db.users.find_one({'_id': ObjectId(user_id)})
    if not user_data:
        return jsonify({'error': 'User not found'}), 404
    
    user_data['_id'] = str(user_data['_id'])
    del user_data['password']
    return jsonify(user_data), 200

@bp.route('/<user_id>/preferences', methods=['PUT'])
def update_preferences(user_id):
    data = request.json
    db.users.update_one(
        {'_id': ObjectId(user_id)},
        {'$set': {'preferences': data}}
    )
    return jsonify({'message': 'Preferences updated successfully'}), 200
