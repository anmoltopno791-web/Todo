from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from models import Todo, User, db

todos_bp = Blueprint('todos', __name__, url_prefix='/api/todos')


def get_current_user():
    """Get current user from JWT token"""
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    return user


@todos_bp.route('/', methods=['GET'])
@jwt_required()
def get_todos():
    """Get all todos for the current user"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        is_completed = request.args.get('is_completed', None, type=lambda v: v.lower() == 'true' if v else None)
        
        query = user.todos
        
        # Filter by completion status if provided
        if is_completed is not None:
            query = query.filter_by(is_completed=is_completed)
        
        # Sort by creation date (newest first)
        query = query.order_by(Todo.created_at.desc())
        
        todos = query.paginate(page=page, per_page=per_page)
        
        return jsonify({
            'success': True,
            'todos': [todo.to_dict() for todo in todos.items],
            'pagination': {
                'total': todos.total,
                'pages': todos.pages,
                'current_page': page,
                'per_page': per_page
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error fetching todos: {str(e)}'}), 500


@todos_bp.route('/<int:todo_id>', methods=['GET'])
@jwt_required()
def get_todo(todo_id):
    """Get a specific todo by ID"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        todo = Todo.query.filter_by(id=todo_id, user_id=user.id).first()
        
        if not todo:
            return jsonify({'success': False, 'message': 'Todo not found'}), 404
        
        return jsonify({
            'success': True,
            'todo': todo.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error fetching todo: {str(e)}'}), 500


@todos_bp.route('/', methods=['POST'])
@jwt_required()
def create_todo():
    """Create a new todo"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data or not data.get('title'):
            return jsonify({'success': False, 'message': 'Title is required'}), 400
        
        # Create new todo
        todo = Todo(
            title=data.get('title'),
            description=data.get('description', ''),
            user_id=user.id,
            priority=data.get('priority', 'normal'),
            due_date=datetime.fromisoformat(data.get('due_date')) if data.get('due_date') else None
        )
        
        db.session.add(todo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Todo created successfully',
            'todo': todo.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error creating todo: {str(e)}'}), 500


@todos_bp.route('/<int:todo_id>', methods=['PUT'])
@jwt_required()
def update_todo(todo_id):
    """Update a todo"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        todo = Todo.query.filter_by(id=todo_id, user_id=user.id).first()
        
        if not todo:
            return jsonify({'success': False, 'message': 'Todo not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'title' in data:
            todo.title = data['title']
        if 'description' in data:
            todo.description = data['description']
        if 'priority' in data:
            todo.priority = data['priority']
        if 'due_date' in data:
            todo.due_date = datetime.fromisoformat(data['due_date']) if data['due_date'] else None
        if 'is_completed' in data:
            todo.is_completed = data['is_completed']
        
        todo.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Todo updated successfully',
            'todo': todo.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error updating todo: {str(e)}'}), 500


@todos_bp.route('/<int:todo_id>/mark-as-read', methods=['PATCH'])
@jwt_required()
def mark_as_read(todo_id):
    """Mark a todo as completed (read)"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        todo = Todo.query.filter_by(id=todo_id, user_id=user.id).first()
        
        if not todo:
            return jsonify({'success': False, 'message': 'Todo not found'}), 404
        
        # Toggle or set completion status
        data = request.get_json() or {}
        is_completed = data.get('is_completed', not todo.is_completed)
        
        todo.is_completed = is_completed
        todo.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Todo marked as {"completed" if is_completed else "incomplete"}',
            'todo': todo.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error updating todo: {str(e)}'}), 500


@todos_bp.route('/<int:todo_id>', methods=['DELETE'])
@jwt_required()
def delete_todo(todo_id):
    """Delete a todo"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        todo = Todo.query.filter_by(id=todo_id, user_id=user.id).first()
        
        if not todo:
            return jsonify({'success': False, 'message': 'Todo not found'}), 404
        
        db.session.delete(todo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Todo deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error deleting todo: {str(e)}'}), 500


@todos_bp.route('/bulk-delete', methods=['DELETE'])
@jwt_required()
def bulk_delete_todos():
    """Delete multiple todos"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        todo_ids = data.get('todo_ids', [])
        
        if not todo_ids:
            return jsonify({'success': False, 'message': 'No todo IDs provided'}), 400
        
        # Delete todos that belong to current user
        deleted_count = Todo.query.filter(
            Todo.id.in_(todo_ids),
            Todo.user_id == user.id
        ).delete()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{deleted_count} todo(s) deleted successfully',
            'deleted_count': deleted_count
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error deleting todos: {str(e)}'}), 500
