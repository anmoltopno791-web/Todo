from flask import jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from functools import wraps
from models import User, db

def register_user(username, email, password):
    """Register a new user"""
    # Check if user already exists
    existing_user = User.query.filter(
        (User.username == username) | (User.email == email)
    ).first()
    
    if existing_user:
        return {
            'success': False,
            'message': 'Username or email already exists'
        }, 409
    
    try:
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        return {
            'success': True,
            'message': 'User registered successfully',
            'user': user.to_dict()
        }, 201
    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'message': f'Error registering user: {str(e)}'
        }, 500


def login_user(username, password):
    """Authenticate user and return JWT token"""
    user = User.query.filter_by(username=username).first()
    
    if not user or not user.check_password(password):
        return {
            'success': False,
            'message': 'Invalid username or password'
        }, 401
    
    try:
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return {
            'success': True,
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        }, 200
    except Exception as e:
        return {
            'success': False,
            'message': f'Error logging in: {str(e)}'
        }, 500


def token_required(fn):
    """Decorator to require JWT token"""
    @wraps(fn)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        return fn(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Get current user from JWT token"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        return user
    except Exception:
        return None
