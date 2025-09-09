from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models import User, Role

# Constants
ADMIN_ACCESS_DENIED = "Acesso restrito a administradores"

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            if not current_user_id:
                return jsonify({"error": "Token inválido ou expirado"}), 401
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": f"Falha na autenticação: {str(e)}"}), 401
    return decorated_function

def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if not user or user.role != Role.ADMIN:
            return jsonify({"error": ADMIN_ACCESS_DENIED}), 403
        return f(*args, **kwargs)
    return decorated_function
